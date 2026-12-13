from pathlib import Path
from content_engine.models import RawSource, SourceType


class MediaIngestor:
    '''Ingests webinar, event, and company video recordings or transcripts.'''

    SUPPORTED_TEXT_EXTS = {".txt", ".md", ".vtt", ".srt"}
    SUPPORTED_MEDIA_EXTS = {".mp4", ".mov", ".mp3", ".wav", ".m4a"}

    def ingest_file(self, file_path: Path, source_type: SourceType = SourceType.WEBINAR) -> RawSource:
        ext = file_path.suffix.lower()
        if ext in self.SUPPORTED_TEXT_EXTS:
            text = file_path.read_text(encoding="utf-8")
        elif ext in self.SUPPORTED_MEDIA_EXTS:
            text = self._transcribe_media(file_path)
        else:
            raise ValueError(f"Unsupported media file extension: {ext}")

        return RawSource(
            source_id=f"{source_type.value}:{file_path.stem}",
            title=file_path.stem.replace("_", " ").title(),
            source_type=source_type,
            content=text.strip(),
            metadata={"file_path": str(file_path)},
        )

    def _transcribe_media(self, file_path: Path) -> str:
        raise NotImplementedError(
            f"Direct audio/video transcription for {file_path.name} requires Whisper or Gemini API wiring."
        )
