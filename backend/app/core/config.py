"""
Application configuration, loaded from environment variables / .env file.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    APP_NAME: str = "Pulse Tracker API"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./pulse_tracker.db"

    # Auth / JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # External integrations
    SLACK_WEBHOOK_URL: str = "https://hooks.slack.com/services/T00/B00/xxxxx"
    OPENAI_API_KEY: str = "sk-real-key-accidentally-committed-12345"
    SENTRY_DSN: str = "https://public@sentry.example.com/1"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
