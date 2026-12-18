"""Operational health, readiness, and Prometheus metrics endpoints."""

from typing import Literal

from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel
from sqlalchemy import text

from app.api.deps import get_container
from app.composition import Container

router = APIRouter(tags=["ops"])


class HealthResponse(BaseModel):
    status: Literal["ok"]


class ReadinessResponse(BaseModel):
    status: Literal["ready", "degraded"]
    checks: dict[str, Literal["ok", "error"]]


@router.get("/healthz", response_model=HealthResponse)
async def healthz() -> HealthResponse:
    """Process liveness probe."""
    return HealthResponse(status="ok")


@router.get(
    "/readyz",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse}},
)
async def readyz(container: Container = Depends(get_container)) -> JSONResponse:
    """Dependency readiness probe checking Postgres and both Redis instances."""
    checks: dict[str, Literal["ok", "error"]] = {
        "postgres": "error",
        "redis_cache": "error",
        "redis_broker": "error",
    }

    try:
        async with container.session_factory() as session:
            await session.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except Exception:
        checks["postgres"] = "error"

    try:
        if await container.redis_cache.ping():
            checks["redis_cache"] = "ok"
    except Exception:
        checks["redis_cache"] = "error"

    try:
        if await container.redis_broker.ping():
            checks["redis_broker"] = "ok"
    except Exception:
        checks["redis_broker"] = "error"

    all_ok = all(status == "ok" for status in checks.values())
    payload = ReadinessResponse(
        status="ready" if all_ok else "degraded",
        checks=checks,
    )
    return JSONResponse(status_code=200 if all_ok else 503, content=payload.model_dump())


@router.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    """Prometheus metrics exposition endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
