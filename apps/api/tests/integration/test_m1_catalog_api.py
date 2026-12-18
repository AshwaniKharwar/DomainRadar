"""Integration tests for M1 seeded catalog, keyset pagination, and API routes."""

import os

import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.composition import build_container
from app.infrastructure.settings import Settings
from app.seed import seed_demo_catalog

_RUN_INTEGRATION = os.getenv("RUN_INTEGRATION_TESTS", "0") == "1"


@pytest.mark.integration
@pytest.mark.skipif(
    not _RUN_INTEGRATION,
    reason="Set RUN_INTEGRATION_TESTS=1 with Postgres and Redis running.",
)
@pytest.mark.asyncio
async def test_seed_demo_is_idempotent_and_populates_catalog() -> None:
    settings = Settings(APP_MODE="demo")
    container = build_container(settings, use_null_pool=True)
    try:
        first = await seed_demo_catalog(container.session_factory)
        second = await seed_demo_catalog(container.session_factory)
        assert first["industries"] == 10
        assert second["domains_created"] == 0
        stats = await container.domain_service.get_stats()
        assert stats.available_domains >= 200
    finally:
        await container.close()


@pytest.mark.integration
@pytest.mark.skipif(
    not _RUN_INTEGRATION,
    reason="Set RUN_INTEGRATION_TESTS=1 with Postgres and Redis running.",
)
def test_m1_endpoints_and_keyset_pagination() -> None:
    app = create_app(Settings(APP_MODE="demo"))
    with TestClient(app) as client:
        stats_resp = client.get("/api/v1/stats")
        assert stats_resp.status_code == 200
        assert stats_resp.json()["available_domains"] >= 200

        # Keyset pagination across two pages of Top Rated
        page1 = client.get("/api/v1/domains?tab=top_rated&limit=25").json()
        assert len(page1["items"]) == 25
        assert page1["has_more"] is True
        assert page1["next_cursor"] is not None

        page2 = client.get(
            f"/api/v1/domains?tab=top_rated&limit=25&cursor={page1['next_cursor']}"
        ).json()
        assert len(page2["items"]) == 25
        ids1 = {i["id"] for i in page1["items"]}
        ids2 = {i["id"] for i in page2["items"]}
        assert ids1.isdisjoint(ids2)

        # Detail + prices + industries + search
        sample_name = page1["items"][0]["name"]
        detail = client.get(f"/api/v1/domains/{sample_name}")
        assert detail.status_code == 200
        assert detail.json()["score"]["total"] is not None
        assert len(detail.json()["price_comparison"]["quotes"]) >= 3

        industries = client.get("/api/v1/industries")
        assert industries.status_code == 200
        assert len(industries.json()) == 10

        search = client.get("/api/v1/search?q=kestrel")
        assert search.status_code == 200
        assert search.json()["classification"] == "keyword"
