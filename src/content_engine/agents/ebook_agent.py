from content_engine.models import EbookDraft


class EbookAgent:
    '''Stage 1: Synthesizes multi-source inputs + Company Brain into a master eBook.'''

    def generate(self, topic: str, context: str, feedback: str = "", demo_mode: bool = True) -> EbookDraft:
        if not demo_mode:
            return self._generate_with_llm(topic, context, feedback)

        chapters = [
            {
                "title": "Chapter 1: Why Traditional Workflows Break at Scale",
                "body": (
                    f"Across webinars, customer interviews, and industry research on {topic}, "
                    "one bottleneck appears repeatedly: quarterly manual reviews catch issues too late."
                ),
            },
            {
                "title": "Chapter 2: Building a Continuous Automation Architecture",
                "body": (
                    "Combining real-time telemetry with automated right-sizing and instant alerts "
                    "lets engineering teams eliminate waste without slowing product delivery."
                ),
            },
            {
                "title": "Chapter 3: Real-World Impact & Implementation Playbook",
                "body": (
                    "Based on verified customer rollouts, teams that onboard core infrastructure "
                    "accounts in phased two-week sprints see measurable ROI within 60 days."
                ),
            },
        ]
        takeaways = [
            "Replace quarterly manual audits with continuous automated monitoring.",
            "Pair automated right-sizing with real-time Slack/alerting workflows.",
            "Start with high-waste staging and non-production environments for rapid ROI.",
        ]

        md_lines = [
            f"# {topic}: The Complete Guide",
            "",
            "*Generated from webinars, web research, and verified Company Brain knowledge.*",
            "",
        ]
        for ch in chapters:
            md_lines.extend([f"## {ch['title']}", "", ch["body"], ""])
        md_lines.append("## Key Takeaways")
        md_lines.extend([f"- {item}" for item in takeaways])

        return EbookDraft(
            title=f"{topic}: The Complete Guide",
            subtitle="A practical playbook built from webinars, research, and customer proof",
            chapters=chapters,
            key_takeaways=takeaways,
            markdown="\n".join(md_lines),
        )

    def _generate_with_llm(self, topic: str, context: str, feedback: str) -> EbookDraft:
        from langchain_openai import ChatOpenAI
        from content_engine.config import settings

        llm = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0.3)
        prompt = (
            f"Write a structured 3-chapter B2B eBook on '{topic}'.\n"
            f"Ground every claim strictly in the provided context.\n"
            f"Revision feedback (if any): {feedback}\n\n"
            f"CONTEXT:\n{context}"
        )
        response = llm.invoke(prompt)
        md = str(response.content)
        return EbookDraft(
            title=f"{topic}: Complete eBook",
            subtitle="Grounded multi-source eBook",
            chapters=[{"title": "Full eBook", "body": md}],
            key_takeaways=["See full chapters above."],
            markdown=md,
        )
