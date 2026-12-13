from pathlib import Path
from typing import List
from content_engine.models import RawSource, SourceType


class CompanyBrain:
    '''Stores and retrieves company features, services, brand voice, and customer stories.'''

    def __init__(self) -> None:
        self._documents: List[RawSource] = []

    def load_directory(self, brain_dir: Path) -> List[RawSource]:
        loaded: List[RawSource] = []
        if not brain_dir.exists():
            return loaded

        for path in sorted(brain_dir.glob("*.md")):
            doc = RawSource(
                source_id=f"brain:{path.stem}",
                title=path.stem.replace("_", " ").title(),
                source_type=SourceType.COMPANY_BRAIN,
                content=path.read_text(encoding="utf-8").strip(),
                metadata={"file_path": str(path)},
            )
            self._documents.append(doc)
            loaded.append(doc)
        return loaded

    def add_sources(self, sources: List[RawSource]) -> None:
        existing_ids = {d.source_id for d in self._documents}
        for src in sources:
            if src.source_id not in existing_ids:
                self._documents.append(src)
                existing_ids.add(src.source_id)

    def retrieve(self, query: str, top_k: int = 5) -> str:
        query_terms = {w.lower() for w in query.split() if len(w) > 2}

        def score(doc: RawSource) -> int:
            text_lower = doc.content.lower()
            return sum(1 for term in query_terms if term in text_lower)

        ranked = sorted(self._documents, key=score, reverse=True)[:top_k]
        blocks = [
            f"### [{doc.source_type.value}] {doc.title} ({doc.source_id})\n{doc.content}"
            for doc in ranked
        ]
        return "\n\n".join(blocks)
