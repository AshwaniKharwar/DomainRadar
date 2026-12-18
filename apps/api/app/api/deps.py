"""FastAPI dependency helpers reading the Container from app state."""

from collections.abc import AsyncGenerator
from typing import cast

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.composition import Container


def get_container(request: Request) -> Container:
    """Return the application Container initialized during lifespan."""
    return cast(Container, request.app.state.container)


async def get_db_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    """Yield a per-request AsyncSession."""
    container = get_container(request)
    async with container.session_factory() as session:
        yield session
