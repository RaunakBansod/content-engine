from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    WEBINAR = "webinar"
    EVENT = "event"
    VIDEO = "video"
    WEB_RESEARCH = "web_research"
    COMPANY_BRAIN = "company_brain"
    CUSTOMER_STORY = "customer_story"


class RawSource(BaseModel):
    source_id: str
    title: str
    source_type: SourceType
    content: str
    metadata: Dict[str, str] = Field(default_factory=dict)


class QAResult(BaseModel):
    passed: bool
    score: float
    feedback: str


class KeywordRecord(BaseModel):
    keyword: str
    monthly_volume: int
    keyword_difficulty: int
    intent: str


class LLMCitationInsight(BaseModel):
    model_name: str  # e.g., ChatGPT, Gemini, Claude, Google AI Overview
    query: str
    cited_urls: List[str]
    why_cited: str
    content_gaps_to_win: List[str]


class AEOOptimizationBrief(BaseModel):
    primary_keyword: str
    secondary_keywords: List[str]
    semrush_keywords: List[KeywordRecord]
    llm_insights: List[LLMCitationInsight]
    recommended_direct_answer: str
    recommended_faq_questions: List[str]
    required_entities: List[str]


class EbookDraft(BaseModel):
    title: str
    subtitle: str
    chapters: List[Dict[str, str]]
    key_takeaways: List[str]
    markdown: str


class CaseStudyDraft(BaseModel):
    title: str
    customer_name: str
    challenge: str
    solution: str
    features_used: List[str]
    results: List[str]
    markdown: str


class BlogPostDraft(BaseModel):
    title: str
    meta_description: str
    target_keywords: List[str]
    aeo_direct_answer: str
    faq_schema_jsonld: str
    markdown: str


class WeeklyPageMetrics(BaseModel):
    week_label: str
    url: str
    asset_type: str  # ebook | case_study | blog
    impressions: int
    clicks: int
    ctr: float
    avg_position: float
    bounce_rate: float
    avg_time_on_page_sec: float


class MonthlyOptimizationReport(BaseModel):
    url: str
    asset_type: str
    diagnosis: str
    priority_actions: List[str]
    aeo_refresh_suggestions: List[str]
    weekly_snapshots: List[WeeklyPageMetrics]


class PipelineState(BaseModel):
    topic: str
    demo_mode: bool = True
    sources: List[RawSource] = Field(default_factory=list)
    brain_context: str = ""
    ebook: Optional[EbookDraft] = None
    ebook_qa: Optional[QAResult] = None
    ebook_retries: int = 0
    case_study: Optional[CaseStudyDraft] = None
    case_study_qa: Optional[QAResult] = None
    case_study_retries: int = 0
    aeo_brief: Optional[AEOOptimizationBrief] = None
    blog_post: Optional[BlogPostDraft] = None
    exported_files: List[str] = Field(default_factory=list)
