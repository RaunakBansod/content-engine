from pathlib import Path
from typing import List, Optional
import typer
from rich.console import Console

from content_engine.models import PipelineState, SourceType
from content_engine.ingestion.company_brain import CompanyBrain
from content_engine.ingestion.media_ingestor import MediaIngestor
from content_engine.ingestion.web_researcher import WebResearcher
from content_engine.analytics.ga4_gsc_tracker import GA4GSCTracker
from content_engine.analytics.performance_optimizer import PerformanceOptimizer
from content_engine.workflow import build_content_engine_graph

app = typer.Typer(help="Multi-Source AI Content Engine: eBook -> Case Study -> AEO/SEO Blog + GA4/GSC Loop")
console = Console()


@app.command()
def run(
    topic: str = typer.Option(..., help="Core topic for the content waterfall"),
    sources: Optional[List[Path]] = typer.Option(None, help="Paths to webinar/event/video transcripts"),
    brain_dir: Path = typer.Option(Path("data/company_brain"), help="Directory containing Company Brain docs"),
    output_dir: Path = typer.Option(Path("outputs"), help="Directory to export generated assets"),
    demo: bool = typer.Option(False, help="Run in offline demo mode without API keys"),
) -> None:
    brain = CompanyBrain()
    brain.load_directory(brain_dir)

    ingestor = MediaIngestor()
    researcher = WebResearcher()

    raw_sources = []
    if sources:
        for src_path in sources:
            raw_sources.append(ingestor.ingest_file(src_path, SourceType.WEBINAR))
    elif demo:
        sample = Path("data/samples/sample_webinar_transcript.txt")
        if sample.exists():
            raw_sources.append(ingestor.ingest_file(sample, SourceType.WEBINAR))

    raw_sources.append(researcher.research_topic(topic, demo_mode=demo))

    graph = build_content_engine_graph(brain=brain, output_dir=output_dir)
    initial_state = PipelineState(topic=topic, demo_mode=demo, sources=raw_sources)
    result = graph.invoke(initial_state)

    console.print("[bold green]Content Engine Waterfall + AEO/SEO Complete![/bold green]")
    for path in result["exported_files"]:
        console.print(f"  -> {path}")


@app.command()
def optimize(
    url: str = typer.Option(..., help="Published eBook, Case Study, or Blog URL"),
    asset_type: str = typer.Option("blog", help="Asset type: ebook | case_study | blog"),
    output_dir: Path = typer.Option(Path("outputs"), help="Directory to save monthly optimization report"),
    demo: bool = typer.Option(False, help="Run with sample 4-week GA4 + GSC metrics"),
) -> None:
    tracker = GA4GSCTracker()
    optimizer = PerformanceOptimizer()

    snapshots = tracker.fetch_last_4_weeks(url=url, asset_type=asset_type, demo_mode=demo)
    report = optimizer.analyze_monthly_performance(
        url=url, asset_type=asset_type, snapshots=snapshots, demo_mode=demo
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "monthly_optimization_report.json"
    report_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")

    console.print("[bold cyan]Monthly GA4 + GSC + AEO Diagnostic Ready![/bold cyan]")
    console.print(f"Diagnosis: {report.diagnosis}")
    console.print(f"Saved report for n8n trigger -> {report_path}")


if __name__ == "__main__":
    app()
