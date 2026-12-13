from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    gemini_api_key: str = ""
    anthropic_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    semrush_api_key: str = ""
    tavily_api_key: str = ""
    ga4_property_id: str = ""
    gsc_site_url: str = ""
    n8n_webhook_url: str = ""
    chroma_persist_dir: Path = Path("./.chroma")
    output_dir: Path = Path("./outputs")
    max_qa_retries: int = 1
    qa_pass_threshold: float = 0.75

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
