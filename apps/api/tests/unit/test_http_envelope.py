"""Unit tests for FastAPI middleware, error envelopes, healthz, and meta."""

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.infrastructure.settings import Settings
from app.shared.errors import DomainNotFoundError


def test_healthz_and_correlation_id() -> None:
    app = create_app(Settings(APP_MODE="demo"))
    with TestClient(app) as client:
        resp = client.get("/healthz", headers={"X-Correlation-ID": "trace-123"})
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
        assert resp.headers["X-Correlation-ID"] == "trace-123"


def test_meta_returns_branding_and_demo_mode() -> None:
    app = create_app(Settings(APP_NAME="DomainRadar", APP_MODE="demo"))
    with TestClient(app) as client:
        resp = client.get("/api/v1/meta")
        assert resp.status_code == 200
        body = resp.json()
        assert body["app_name"] == "DomainRadar"
        assert body["app_mode"] == "demo"
        assert body["has_trending"] is False
        assert body["has_auctions"] is False
        assert body["active_providers"] == ["demo"]


def test_app_error_is_normalized_to_error_envelope() -> None:
    app = create_app(Settings(APP_MODE="demo"))
    test_router = APIRouter()

    @test_router.get("/api/v1/_test-error")
    async def trigger_error() -> None:
        raise DomainNotFoundError("Domain example.com not found.")

    app.include_router(test_router)

    with TestClient(app) as client:
        resp = client.get("/api/v1/_test-error", headers={"X-Correlation-ID": "err-42"})
        assert resp.status_code == 404
        assert resp.json() == {
            "error": {
                "code": "DOMAIN_NOT_FOUND",
                "message": "Domain example.com not found.",
                "details": None,
                "correlation_id": "err-42",
            }
        }
