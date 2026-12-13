from typing import List
from content_engine.models import (
    AEOOptimizationBrief,
    KeywordRecord,
    LLMCitationInsight,
)


class LLMCitationAnalyzer:
    '''Probes ChatGPT, Gemini, Claude, and AI Overviews for target keywords,
    analyzes why cited pages win LLM answers, and compiles an AEO brief.'''

    TARGET_ENGINES = ["ChatGPT", "Gemini", "Claude", "Google AI Overview"]

    def build_aeo_brief(
        self,
        topic: str,
        keywords: List[KeywordRecord],
        demo_mode: bool = True,
    ) -> AEOOptimizationBrief:
        primary = keywords[0].keyword if keywords else topic.lower()
        secondary = [k.keyword for k in keywords[1:]]

        if demo_mode:
            insights = [
                LLMCitationInsight(
                    model_name="ChatGPT",
                    query=f"What is the best approach to {primary}?",
                    cited_urls=["https://example.com/finops-playbook"],
                    why_cited="Opens with a crisp 50-word definition, numbered implementation steps, and quantified ROI benchmarks.",
                    content_gaps_to_win=[
                        "Include a real customer deployment timeline (under 2 weeks)",
                        "Add a before-vs-after cost comparison table",
                    ],
                ),
                LLMCitationInsight(
                    model_name="Gemini",
                    query=f"How do engineering teams automate {primary}?",
                    cited_urls=["https://example.com/cloud-automation-guide"],
                    why_cited="Uses clear H2 question headings, entity-rich architecture terms, and FAQPage JSON-LD schema.",
                    content_gaps_to_win=[
                        "Pair each product capability with measurable engineering impact",
                        "Embed structured FAQ schema answering 3 high-intent buyer questions",
                    ],
                ),
                LLMCitationInsight(
                    model_name="Claude",
                    query=f"Key pitfalls in {primary}",
                    cited_urls=["https://example.com/engineering-cost-lessons"],
                    why_cited="Balances trade-offs objectively with concrete numbers rather than generic marketing claims.",
                    content_gaps_to_win=[
                        "Highlight why quarterly manual audits fail and how real-time anomaly alerts close the gap",
                    ],
                ),
            ]
        else:
            # Production: query OpenAI, Gemini, Anthropic APIs + scrape cited URLs with Tavily/Firecrawl
            insights = self._probe_live_llms(primary)

        return AEOOptimizationBrief(
            primary_keyword=primary,
            secondary_keywords=secondary,
            semrush_keywords=keywords,
            llm_insights=insights,
            recommended_direct_answer=(
                f"{topic} works best when teams replace quarterly manual reviews with continuous "
                "telemetry-driven right-sizing and real-time spend anomaly alerts—typically cutting "
                "idle infrastructure waste by 25–35% without slowing deployments."
            ),
            recommended_faq_questions=[
                f"How fast can teams see ROI from {primary}?",
                f"Does {primary} slow down engineering release velocity?",
                f"What metrics matter most when measuring {primary}?",
            ],
            required_entities=[
                "AutoScale Engine",
                "Anomaly Guard",
                "Kubernetes right-sizing",
                "FinOps",
                "Real-time spend anomaly detection",
            ],
        )

    def _probe_live_llms(self, primary_keyword: str) -> List[LLMCitationInsight]:
        raise NotImplementedError(
            "Wire OPENAI_API_KEY, GEMINI_API_KEY, and ANTHROPIC_API_KEY for live multi-LLM citation probing."
        )
