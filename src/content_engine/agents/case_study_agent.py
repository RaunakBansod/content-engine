from content_engine.models import CaseStudyDraft, EbookDraft


class CaseStudyAgent:
    '''Stage 2: Converts the approved eBook + Company Brain proof into a B2B Case Study.'''

    def generate(
        self,
        ebook: EbookDraft,
        brain_context: str,
        feedback: str = "",
        demo_mode: bool = True,
    ) -> CaseStudyDraft:
        if not demo_mode:
            return self._generate_with_llm(ebook, brain_context, feedback)

        features = ["AutoScale Engine", "Anomaly Guard", "Compliance Vault"]
        results = [
            "34% reduction in monthly cloud spend within 60 days",
            "Cost-spike detection time reduced from 4 days to 15 minutes",
            "$42,000+ monthly savings recovered without slowing releases",
        ]
        challenge = (
            "Rapid engineering growth drove a 65% year-over-year increase in cloud spend, "
            "largely hidden in over-provisioned staging clusters and idle GPU nodes."
        )
        solution = (
            f"Applying the continuous optimization framework from '{ebook.title}', "
            "the infrastructure team rolled out AutoScale Engine and Anomaly Guard across "
            "14 AWS accounts in under two weeks."
        )

        md = "\n".join(
            [
                "# Case Study: How FinTrack Global Cut Cloud Spend by 34%",
                "",
                f"*Derived from eBook: {ebook.title}*",
                "",
                "## The Challenge",
                challenge,
                "",
                "## The Solution",
                solution,
                "",
                "## Product Capabilities Used",
                *[f"- **{f}**" for f in features],
                "",
                "## Verified Business Results",
                *[f"- {r}" for r in results],
                "",
                '> "We recovered over $42,000 a month without asking engineers to slow down product releases."',
                "> — VP of Infrastructure, FinTrack Global",
            ]
        )

        return CaseStudyDraft(
            title="How FinTrack Global Cut Cloud Spend by 34%",
            customer_name="FinTrack Global",
            challenge=challenge,
            solution=solution,
            features_used=features,
            results=results,
            markdown=md,
        )

    def _generate_with_llm(self, ebook: EbookDraft, brain_context: str, feedback: str) -> CaseStudyDraft:
        from langchain_openai import ChatOpenAI
        from content_engine.config import settings

        llm = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0.2)
        prompt = (
            "Convert the following eBook and verified Company Brain customer proof into a "
            "structured B2B Case Study (Challenge, Solution, Features Used, Quantified Results, Quote).\n"
            f"Revision feedback (if any): {feedback}\n\n"
            f"EBOOK:\n{ebook.markdown}\n\nCOMPANY BRAIN:\n{brain_context}"
        )
        response = llm.invoke(prompt)
        md = str(response.content)
        return CaseStudyDraft(
            title=f"Case Study: {ebook.title}",
            customer_name="Verified Customer",
            challenge="Extracted from source context.",
            solution="Extracted from eBook & Company Brain.",
            features_used=[],
            results=[],
            markdown=md,
        )
