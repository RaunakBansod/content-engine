from typing import List
from content_engine.config import settings
from content_engine.models import KeywordRecord


class SemrushClient:
    '''Fetches SEO keyword volume, difficulty, and search intent via SEMrush API.'''

    def fetch_keywords(self, topic: str, demo_mode: bool = True) -> List[KeywordRecord]:
        if demo_mode or not settings.semrush_api_key:
            base = topic.lower()
            return [
                KeywordRecord(
                    keyword=base,
                    monthly_volume=4400,
                    keyword_difficulty=48,
                    intent="informational",
                ),
                KeywordRecord(
                    keyword=f"how to implement {base}",
                    monthly_volume=1900,
                    keyword_difficulty=36,
                    intent="commercial",
                ),
                KeywordRecord(
                    keyword=f"best tools for {base}",
                    monthly_volume=2600,
                    keyword_difficulty=54,
                    intent="commercial",
                ),
            ]

        # Production SEMrush Phrase Related API call
        import httpx

        url = "https://api.semrush.com/"
        params = {
            "type": "phrase_related",
            "key": settings.semrush_api_key,
            "phrase": topic,
            "database": "us",
            "export_columns": "Ph,Nq,Kd,In",
            "display_limit": 5,
        }
        resp = httpx.get(url, params=params, timeout=20.0)
        resp.raise_for_status()
        lines = resp.text.strip().splitlines()[1:]
        records: List[KeywordRecord] = []
        for line in lines:
            parts = line.split(";")
            if len(parts) >= 4:
                records.append(
                    KeywordRecord(
                        keyword=parts[0],
                        monthly_volume=int(parts[1] or 0),
                        keyword_difficulty=int(float(parts[2] or 50)),
                        intent=parts[3] or "informational",
                    )
                )
        return records
