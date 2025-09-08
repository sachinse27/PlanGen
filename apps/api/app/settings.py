
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    env: str = "dev"
    port: int = 8080
    jwt_secret: str = "change_me"
    allowed_origins: str = "http://localhost:3000"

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
    llm_provider: str = "openai"  # "openai" or "anthropic"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    llm_model_small: str = "gpt-4o-mini"
    llm_model_main: str = "gpt-4o-mini"
    claude_model_small: str = "claude-3-haiku-20240307"
    claude_model_main: str = "claude-3-5-sonnet-20241022"

    class Config:
        env_file = "../../infra/example.env"

@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore
