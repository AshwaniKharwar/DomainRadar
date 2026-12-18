"""Unit tests for Settings validation invariants."""

import pytest
from pydantic import ValidationError as PydanticValidationError

from app.infrastructure.settings import Settings


def test_default_settings_allow_local_demo() -> None:
    settings = Settings()
    assert settings.APP_NAME == "DomainRadar"
    assert settings.APP_MODE == "demo"
    assert settings.is_demo_mode is True


def test_production_refuses_demo_mode_without_explicit_override() -> None:
    with pytest.raises(PydanticValidationError, match="ALLOW_DEMO_IN_PROD=true"):
        Settings(
            ENVIRONMENT="production",
            APP_MODE="demo",
            ALLOW_DEMO_IN_PROD=False,
            SESSION_SECRET="a-very-long-production-session-secret-value-123",
            REVALIDATION_SECRET="prod-revalidation-secret-value",
        )


def test_production_allows_demo_when_explicitly_enabled() -> None:
    settings = Settings(
        ENVIRONMENT="production",
        APP_MODE="demo",
        ALLOW_DEMO_IN_PROD=True,
        SESSION_SECRET="a-very-long-production-session-secret-value-123",
        REVALIDATION_SECRET="prod-revalidation-secret-value",
    )
    assert settings.APP_MODE == "demo"


def test_production_rejects_default_session_secret() -> None:
    with pytest.raises(PydanticValidationError, match="SESSION_SECRET"):
        Settings(
            ENVIRONMENT="production",
            APP_MODE="live",
            SESSION_SECRET="change-me-in-production-min-32-chars",
            REVALIDATION_SECRET="prod-revalidation-secret-value",
        )
