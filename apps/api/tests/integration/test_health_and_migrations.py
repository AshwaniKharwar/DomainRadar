"""Integration tests requiring running Postgres and Redis instances."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.main import create_app
from app.composition import build_container
from app.infrastructure.settings import Settings

_RUN_INTEGRATION = os.getenv("RUN_INTEGRATION_TESTS", "0") == "1"


@pytest.mark.integration
@pytest.mark.skipif(
    not _RUN_INTEGRATION,
    reason="Set RUN_INTEGRATION_TESTS=1 with Postgres and Redis running.",
)
def test_readyz_against_live_services() -> None:
    settings = Settings()
    app = create_app(settings)
    with TestClient(app) as client:
        resp = client.get("/readyz")
        assert resp.status_code == 200
        assert resp.json() == {
            "status": "ready",
            "checks": {
                "postgres": "ok",
                "redis_cache": "ok",
                "redis_broker": "ok",
            },
        }


@pytest.mark.integration
@pytest.mark.skipif(
    not _RUN_INTEGRATION,
    reason="Set RUN_INTEGRATION_TESTS=1 with Postgres and Redis running.",
)
@pytest.mark.asyncio
async def test_pg_trgm_extension_installed() -> None:
    container = build_container(Settings())
    try:
        async with container.session_factory() as session:
            result = await session.execute(
                text("SELECT extname FROM pg_extension WHERE extname = 'pg_trgm'")
            )
            assert result.scalar_one_or_none() == "pg_trgm"
    finally:
        await container.close()
