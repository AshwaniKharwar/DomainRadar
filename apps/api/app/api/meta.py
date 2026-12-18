"""Public application metadata endpoint for branding, mode, and feature flags."""

from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import get_container
from app.composition import Container

router = APIRouter(prefix="/api/v1", tags=["meta"])


class MetaResponse(BaseModel):
    app_name: str
    app_tagline: str
    app_mode: Literal["demo", "live"]
    has_trending: bool
    has_auctions: bool
    active_providers: list[str]


@router.get("/meta", response_model=MetaResponse)
async def get_meta(container: Container = Depends(get_container)) -> MetaResponse:
    """Return runtime branding, demo/live indicator, and gated navigation flags."""
    return MetaResponse(
        app_name=container.settings.APP_NAME,
        app_tagline=container.settings.APP_TAGLINE,
        app_mode=container.settings.APP_MODE,
        has_trending=False,
        has_auctions=False,
        active_providers=[p.id for p in container.providers if p.enabled],
    )
