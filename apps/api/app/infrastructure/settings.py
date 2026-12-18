"""Validated application configuration loaded from environment variables."""

from decimal import Decimal
from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Fail-fast application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # Branding & Runtime Mode
    APP_NAME: str = "DomainRadar"
    APP_TAGLINE: str = "Discover available domains and compare registrar pricing."
    APP_MODE: Literal["demo", "live"] = "demo"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"
    ALLOW_DEMO_IN_PROD: bool = False

    # URLs
    PUBLIC_BASE_URL: str = "http://localhost"
    API_INTERNAL_URL: str = "http://api:8000"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://domainradar:domainradar@postgres:5432/domainradar"
    DATABASE_SYNC_URL: str = (
        "postgresql+psycopg://domainradar:domainradar@postgres:5432/domainradar"
    )

    # Redis (split broker vs cache)
    REDIS_BROKER_URL: str = "redis://redis-broker:6379/0"
    REDIS_CACHE_URL: str = "redis://redis-cache:6379/0"

    # Celery
    CELERY_BROKER_VISIBILITY_TIMEOUT_SECONDS: int = Field(default=3600, ge=60)
    CELERY_TIMEZONE: str = "UTC"

    # Logging & Observability
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    SENTRY_DSN: str | None = None

    # AI (Gemini API - M3+)
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    AI_MONTHLY_BUDGET_USD: Decimal = Field(default=Decimal("50.00"), ge=Decimal("0"))

    # Security / Auth / Optional Integrations
    SESSION_SECRET: str = "change-me-in-production-min-32-chars"
    REVALIDATION_SECRET: str = "change-me-in-production"
    GOOGLE_OAUTH_CLIENT_ID: str | None = None
    GOOGLE_OAUTH_CLIENT_SECRET: str | None = None
    TURNSTILE_SITE_KEY: str | None = None
    TURNSTILE_SECRET_KEY: str | None = None
    RESEND_API_KEY: str | None = None
    EMAIL_FROM_ADDRESS: str = "alerts@example.com"

    @model_validator(mode="after")
    def validate_safety_invariants(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            if self.APP_MODE == "demo" and not self.ALLOW_DEMO_IN_PROD:
                raise ValueError(
                    "Refusing to start in production with APP_MODE=demo "
                    "unless ALLOW_DEMO_IN_PROD=true."
                )
            if self.SESSION_SECRET.startswith("change-me") or len(self.SESSION_SECRET) < 32:
                raise ValueError(
                    "SESSION_SECRET must be at least 32 non-default characters in production."
                )
            if self.REVALIDATION_SECRET.startswith("change-me"):
                raise ValueError("REVALIDATION_SECRET must be overridden in production.")
        return self

    @property
    def is_demo_mode(self) -> bool:
        return self.APP_MODE == "demo"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached validated Settings instance."""
    return Settings()
