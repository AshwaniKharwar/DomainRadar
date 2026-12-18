"""Unit tests for the composition root and demo/live isolation."""

import pytest

from app.composition import build_container
from app.infrastructure.settings import Settings


@pytest.mark.asyncio
async def test_demo_mode_registers_demo_provider() -> None:
    settings = Settings(APP_MODE="demo")
    container = build_container(settings)
    try:
        assert any(p.is_demo for p in container.providers)
    finally:
        await container.close()


@pytest.mark.asyncio
async def test_live_mode_never_registers_demo_provider() -> None:
    settings = Settings(APP_MODE="live")
    container = build_container(settings)
    try:
        assert all(not p.is_demo for p in container.providers)
    finally:
        await container.close()
