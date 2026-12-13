from pathlib import Path
from content_engine.models import PipelineState, SourceType
from content_engine.ingestion.company_brain import CompanyBrain
from content_engine.ingestion.media_ingestor import MediaIngestor
from content_engine.ingestion.web_researcher import WebResearcher
from content_engine.analytics.ga4_gsc_tracker import GA4GSCTracker
from content_engine.analytics.performance_optimizer import PerformanceOptimizer
from content_engine.workflow import build_content_engine_graph


def test_cascading_waterfall_with_aeo_demo(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    brain = CompanyBrain()
    brain.load_directory(repo_root / "data" / "company_brain")

    ingestor = MediaIngestor()
    webinar = ingestor.ingest_file(
        repo_root / "data" / "samples" / "sample_webinar_transcript.txt",
        SourceType.WEBINAR,
    )
    research = WebResearcher().research_topic("Cloud Cost Optimization", demo_mode=True)

    graph = build_content_engine_graph(brain=brain, output_dir=tmp_path)
    result = graph.invoke(
        PipelineState(
            topic="Cloud Cost Optimization",
            demo_mode=True,
            sources=[webinar, research],
        )
    )

    assert (tmp_path / "01_ebook.md").exists()
    assert (tmp_path / "02_case_study.md").exists()
    assert (tmp_path / "03_aeo_seo_blog.md").exists()
    assert (tmp_path / "aeo_research_brief.json").exists()
    assert result["aeo_brief"].primary_keyword == "cloud cost optimization"
    assert len(result["aeo_brief"].llm_insights) >= 3


def test_monthly_ga4_gsc_optimizer_demo() -> None:
    tracker = GA4GSCTracker()
    optimizer = PerformanceOptimizer()
    snapshots = tracker.fetch_last_4_weeks(
        url="https://example.com/blog/cloud-cost-optimization",
        asset_type="blog",
        demo_mode=True,
    )
    report = optimizer.analyze_monthly_performance(
        url="https://example.com/blog/cloud-cost-optimization",
        asset_type="blog",
        snapshots=snapshots,
        demo_mode=True,
    )
    assert len(report.priority_actions) >= 3
    assert len(report.aeo_refresh_suggestions) >= 2
