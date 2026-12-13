import json
from pathlib import Path
from typing import Any, Dict
from langgraph.graph import END, StateGraph

from content_engine.config import settings
from content_engine.models import PipelineState
from content_engine.ingestion.company_brain import CompanyBrain
from content_engine.agents.ebook_agent import EbookAgent
from content_engine.agents.case_study_agent import CaseStudyAgent
from content_engine.agents.blog_agent import BlogAgent
from content_engine.agents.qa_reviewer import QAReviewer
from content_engine.seo_aeo.semrush_client import SemrushClient
from content_engine.seo_aeo.llm_citation_analyzer import LLMCitationAnalyzer


def build_content_engine_graph(brain: CompanyBrain, output_dir: Path):
    ebook_agent = EbookAgent()
    case_study_agent = CaseStudyAgent()
    blog_agent = BlogAgent()
    qa_reviewer = QAReviewer()
    semrush_client = SemrushClient()
    citation_analyzer = LLMCitationAnalyzer()

    def retrieve_context_node(state: PipelineState) -> Dict[str, Any]:
        brain.add_sources(state.sources)
        context = brain.retrieve(state.topic, top_k=6)
        return {"brain_context": context}

    def generate_ebook_node(state: PipelineState) -> Dict[str, Any]:
        feedback = state.ebook_qa.feedback if state.ebook_qa and not state.ebook_qa.passed else ""
        ebook = ebook_agent.generate(
            topic=state.topic,
            context=state.brain_context,
            feedback=feedback,
            demo_mode=state.demo_mode,
        )
        return {"ebook": ebook, "ebook_retries": state.ebook_retries + 1}

    def review_ebook_node(state: PipelineState) -> Dict[str, Any]:
        qa = qa_reviewer.review(state.ebook.markdown, state.brain_context)
        return {"ebook_qa": qa}

    def route_after_ebook_qa(state: PipelineState) -> str:
        if state.ebook_qa and not state.ebook_qa.passed and state.ebook_retries <= settings.max_qa_retries:
            return "generate_ebook"
        return "generate_case_study"

    def generate_case_study_node(state: PipelineState) -> Dict[str, Any]:
        feedback = (
            state.case_study_qa.feedback
            if state.case_study_qa and not state.case_study_qa.passed
            else ""
        )
        case_study = case_study_agent.generate(
            ebook=state.ebook,
            brain_context=state.brain_context,
            feedback=feedback,
            demo_mode=state.demo_mode,
        )
        return {"case_study": case_study, "case_study_retries": state.case_study_retries + 1}

    def review_case_study_node(state: PipelineState) -> Dict[str, Any]:
        qa = qa_reviewer.review(state.case_study.markdown, state.brain_context)
        return {"case_study_qa": qa}

    def route_after_case_study_qa(state: PipelineState) -> str:
        if (
            state.case_study_qa
            and not state.case_study_qa.passed
            and state.case_study_retries <= settings.max_qa_retries
        ):
            return "generate_case_study"
        return "aeo_seo_research"

    def aeo_seo_research_node(state: PipelineState) -> Dict[str, Any]:
        keywords = semrush_client.fetch_keywords(state.topic, demo_mode=state.demo_mode)
        brief = citation_analyzer.build_aeo_brief(
            topic=state.topic,
            keywords=keywords,
            demo_mode=state.demo_mode,
        )
        return {"aeo_brief": brief}

    def generate_aeo_blog_node(state: PipelineState) -> Dict[str, Any]:
        blog = blog_agent.generate(
            case_study=state.case_study,
            aeo_brief=state.aeo_brief,
            demo_mode=state.demo_mode,
        )
        return {"blog_post": blog}

    def export_assets_node(state: PipelineState) -> Dict[str, Any]:
        output_dir.mkdir(parents=True, exist_ok=True)
        ebook_path = output_dir / "01_ebook.md"
        case_path = output_dir / "02_case_study.md"
        blog_path = output_dir / "03_aeo_seo_blog.md"
        aeo_path = output_dir / "aeo_research_brief.json"
        manifest_path = output_dir / "pipeline_manifest.json"

        ebook_path.write_text(state.ebook.markdown, encoding="utf-8")
        case_path.write_text(state.case_study.markdown, encoding="utf-8")
        blog_path.write_text(state.blog_post.markdown, encoding="utf-8")
        aeo_path.write_text(state.aeo_brief.model_dump_json(indent=2), encoding="utf-8")

        manifest = {
            "topic": state.topic,
            "sources_used": [s.source_id for s in state.sources],
            "ebook_title": state.ebook.title,
            "case_study_title": state.case_study.title,
            "blog_title": state.blog_post.title,
            "primary_seo_keyword": state.aeo_brief.primary_keyword,
            "llms_analyzed": [i.model_name for i in state.aeo_brief.llm_insights],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        return {
            "exported_files": [
                str(ebook_path),
                str(case_path),
                str(blog_path),
                str(aeo_path),
                str(manifest_path),
            ]
        }

    graph = StateGraph(PipelineState)
    graph.add_node("retrieve_context", retrieve_context_node)
    graph.add_node("generate_ebook", generate_ebook_node)
    graph.add_node("review_ebook", review_ebook_node)
    graph.add_node("generate_case_study", generate_case_study_node)
    graph.add_node("review_case_study", review_case_study_node)
    graph.add_node("aeo_seo_research", aeo_seo_research_node)
    graph.add_node("generate_aeo_blog", generate_aeo_blog_node)
    graph.add_node("export_assets", export_assets_node)

    graph.set_entry_point("retrieve_context")
    graph.add_edge("retrieve_context", "generate_ebook")
    graph.add_edge("generate_ebook", "review_ebook")
    graph.add_conditional_edges(
        "review_ebook",
        route_after_ebook_qa,
        {"generate_ebook": "generate_ebook", "generate_case_study": "generate_case_study"},
    )
    graph.add_edge("generate_case_study", "review_case_study")
    graph.add_conditional_edges(
        "review_case_study",
        route_after_case_study_qa,
        {"generate_case_study": "generate_case_study", "aeo_seo_research": "aeo_seo_research"},
    )
    graph.add_edge("aeo_seo_research", "generate_aeo_blog")
    graph.add_edge("generate_aeo_blog", "export_assets")
    graph.add_edge("export_assets", END)

    return graph.compile()
