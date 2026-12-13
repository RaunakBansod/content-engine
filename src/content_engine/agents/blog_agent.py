import json
from content_engine.models import AEOOptimizationBrief, BlogPostDraft, CaseStudyDraft


class BlogAgent:
    '''Stage 3: Converts the approved Case Study + AEO/SEO Brief into a blog post
    optimized for Google Search, AI Overviews, ChatGPT, Gemini, and Claude.'''

    def generate(
        self,
        case_study: CaseStudyDraft,
        aeo_brief: AEOOptimizationBrief,
        demo_mode: bool = True,
    ) -> BlogPostDraft:
        if not demo_mode:
            return self._generate_with_llm(case_study, aeo_brief)

        title = f"How to Master {aeo_brief.primary_keyword.title()}: 34% Savings in 60 Days"
        meta = (
            f"Learn how {case_study.customer_name} used {aeo_brief.primary_keyword} to cut cloud "
            "spend by 34% and detect anomalies in 15 minutes without slowing releases."
        )
        keywords = [aeo_brief.primary_keyword, *aeo_brief.secondary_keywords]

        faq_entities = [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": aeo_brief.recommended_direct_answer,
                },
            }
            for q in aeo_brief.recommended_faq_questions
        ]
        faq_schema = json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": faq_entities,
            },
            indent=2,
        )

        md = "\n".join(
            [
                f"# {title}",
                "",
                f"**Meta Description:** {meta}",
                f"**Primary Keyword (SEMrush):** {aeo_brief.primary_keyword}",
                f"**Secondary Keywords:** {', '.join(aeo_brief.secondary_keywords)}",
                "",
                "## Quick Answer (AEO Summary)",
                f"> {aeo_brief.recommended_direct_answer}",
                "",
                "## Before vs. After Continuous Automation",
                "| Metric | Quarterly Manual Audits | Automated FinOps (FinTrack Global) |",
                "| :--- | :--- | :--- |",
                "| Spend Spike Detection | 4 days | 15 minutes |",
                "| Monthly Cloud Savings | Reactive / ad-hoc | 34% reduction ($42k+/mo) |",
                "| Onboarding Time | Multi-quarter | Under 2 weeks (14 AWS accounts) |",
                "",
                f"## How {case_study.customer_name} Executed the Shift",
                case_study.solution,
                "",
                "## Key Verified Results",
                *[f"- {r}" for r in case_study.results],
                "",
                "## Frequently Asked Questions",
                *[f"### {q}\n{aeo_brief.recommended_direct_answer}\n" for q in aeo_brief.recommended_faq_questions],
                "## Structured FAQ Schema (JSON-LD)",
                "```json",
                faq_schema,
                "```",
            ]
        )

        return BlogPostDraft(
            title=title,
            meta_description=meta,
            target_keywords=keywords,
            aeo_direct_answer=aeo_brief.recommended_direct_answer,
            faq_schema_jsonld=faq_schema,
            markdown=md,
        )

    def _generate_with_llm(
        self, case_study: CaseStudyDraft, aeo_brief: AEOOptimizationBrief
    ) -> BlogPostDraft:
        from langchain_openai import ChatOpenAI
        from content_engine.config import settings

        llm = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0.35)
        prompt = (
            "Write a market-ready SEO + AEO blog post from the Case Study below.\n"
            f"Primary Keyword: {aeo_brief.primary_keyword}\n"
            f"Secondary Keywords: {', '.join(aeo_brief.secondary_keywords)}\n"
            f"LLM Citation Gaps to Win: {[i.content_gaps_to_win for i in aeo_brief.llm_insights]}\n"
            "Requirements: Start with a 50-word Direct Answer box for AI Overviews/LLMs, include "
            "a comparison table, question-based H2s, verified stats, and an FAQ section.\n\n"
            f"CASE STUDY:\n{case_study.markdown}"
        )
        response = llm.invoke(prompt)
        return BlogPostDraft(
            title=f"Blog: {case_study.title}",
            meta_description=f"AEO/SEO guide based on {case_study.title}",
            target_keywords=[aeo_brief.primary_keyword, *aeo_brief.secondary_keywords],
            aeo_direct_answer=aeo_brief.recommended_direct_answer,
            faq_schema_jsonld=json.dumps(
                {
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": aeo_brief.recommended_direct_answer,
                            },
                        }
                        for q in aeo_brief.recommended_faq_questions
                    ],
                },
                indent=2,
            ),
            markdown=str(response.content),
        )
