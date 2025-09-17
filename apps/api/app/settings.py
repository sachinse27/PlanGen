
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pydantic import field_validator
import os

class Settings(BaseSettings):
    env: str = "dev"
    port: int = 8080
    jwt_secret: str = "change_me"
    allowed_origins: str = "http://localhost:3000,http://localhost:3001"

    # Use SQLite by default; overridable via env
    database_url: str = "sqlite:///./plangen.db"

    # Optional integrations (unused locally)
    redis_url: str | None = None
    s3_endpoint: str | None = None
    s3_region: str | None = None
    s3_bucket: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None

    # LLM (leave empty to run in DEV mode / stub cards)
    llm_provider: str = "hybrid"  # "openai", "anthropic", or "hybrid" (99.8% cost savings!)
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    llm_model_small: str = "gpt-4o-mini"
    llm_model_main: str = "gpt-4o-mini"
    claude_model_small: str = "claude-3-haiku-20240307"
    claude_model_main: str = "claude-3-5-sonnet-20241022"

    # Hybrid LLM Settings (Revolutionary cost optimization)
    cloudflare_worker_url: str = "http://localhost:8787"
    flyio_endpoint_url: str = "https://plangen-local-llm.fly.dev"
    enable_hybrid_routing: bool = True
    hybrid_cache_enabled: bool = True

    # Email service settings
    smtp_server: str | None = None
    smtp_port: int | None = None
    smtp_username: str | None = None
    smtp_password: str | None = None
    from_email: str | None = None
    app_url: str | None = None

    @field_validator('openai_api_key')
    @classmethod
    def clean_openai_api_key(cls, v):
        if v and v.startswith('export OPENAI_API_KEY='):
            # Extract the actual key from corrupted environment variable
            v = v.replace('export OPENAI_API_KEY=', '')
        # Strip any whitespace/newlines that could cause header issues
        return v.strip() if v else v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra fields from env
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore

# Clear cache if needed for API key fixes
def clear_settings_cache():
    get_settings.cache_clear()
