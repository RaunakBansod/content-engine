from content_engine.models import RawSource, SourceType


class WebResearcher:
    '''Collects external web research notes or search snippets for a topic.'''

    def research_topic(self, topic: str, demo_mode: bool = True) -> RawSource:
        if demo_mode:
            content = (
                f"Industry Research Summary for {topic}: "
                "Organizations shifting from manual quarterly audits to continuous automation "
                "report faster anomaly detection and lower operational waste."
            )
            return RawSource(
                source_id="web_research:demo_summary",
                title=f"Web Research: {topic}",
                source_type=SourceType.WEB_RESEARCH,
                content=content,
                metadata={"mode": "demo"},
            )

        raise NotImplementedError("Configure TAVILY_API_KEY and implement live web search.")
