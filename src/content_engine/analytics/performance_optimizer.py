from typing import List
from content_engine.models import MonthlyOptimizationReport, WeeklyPageMetrics


class PerformanceOptimizer:
    '''Monthly LLM diagnostic engine triggered by n8n to analyze GA4 + GSC reports
    and generate concrete SEO + AEO refresh recommendations.'''

    def analyze_monthly_performance(
        self,
        url: str,
        asset_type: str,
        snapshots: List[WeeklyPageMetrics],
        demo_mode: bool = True,
    ) -> MonthlyOptimizationReport:
        if not snapshots:
            raise ValueError("At least one weekly GA4/GSC snapshot is required for monthly analysis.")
        latest = snapshots[-1]
        first = snapshots[0]
        impressions_growth = latest.impressions - first.impressions

        if not demo_mode:
            return self._analyze_with_llm(url, asset_type, snapshots)

        diagnosis = (
            f"Impressions rose by +{impressions_growth} over 4 weeks (position improved from "
            f"{first.avg_position} to {latest.avg_position}), showing strong search discovery, "
            f"but CTR slipped to {latest.ctr}% while bounce rate climbed to {latest.bounce_rate}% "
            f"and average time on page fell to {latest.avg_time_on_page_sec:.0f}s. Readers and AI "
            "crawlers are finding the page, yet the headline/intro is not matching immediate intent."
        )

        priority_actions = [
            "Rewrite the H1 and SEO title tag to lead with the quantified outcome (34% spend reduction) to lift CTR from 2.35% toward 4.5%+.",
            "Move the 50-word Direct Answer summary and benchmark comparison table above the fold to cut bounce rate below 50%.",
            "Add an interactive ROI checklist or jump links under the intro to increase average time on page past 150 seconds.",
        ]

        aeo_refresh = [
            "Re-query ChatGPT, Gemini, and Google AI Overviews for top GSC queries where position is 6–10 and close any newly cited competitor subtopics.",
            "Expand the FAQPage JSON-LD block with the top 3 rising question queries from Google Search Console.",
        ]

        return MonthlyOptimizationReport(
            url=url,
            asset_type=asset_type,
            diagnosis=diagnosis,
            priority_actions=priority_actions,
            aeo_refresh_suggestions=aeo_refresh,
            weekly_snapshots=snapshots,
        )

    def _analyze_with_llm(
        self, url: str, asset_type: str, snapshots: List[WeeklyPageMetrics]
    ) -> MonthlyOptimizationReport:
        from langchain_openai import ChatOpenAI
        from content_engine.config import settings

        llm = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0.2)
        metrics_json = [s.model_dump() for s in snapshots]
        prompt = (
            f"Analyze 4 weeks of GA4 & GSC metrics for this {asset_type} page ({url}).\n"
            f"Metrics: {metrics_json}\n"
            "Explain why it is performing this way and give 3 concrete SEO/CRO edits + 2 AEO edits."
        )
        resp = llm.invoke(prompt)
        return MonthlyOptimizationReport(
            url=url,
            asset_type=asset_type,
            diagnosis=str(resp.content),
            priority_actions=["Review LLM diagnostic recommendations above."],
            aeo_refresh_suggestions=["Refresh FAQ schema and direct answer block."],
            weekly_snapshots=snapshots,
        )
