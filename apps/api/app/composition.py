"""Composition root wiring infrastructure and module services from validated Settings."""

from __future__ import annotations

from dataclasses import dataclass

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.infrastructure.db import create_engine, create_session_factory
from app.infrastructure.redis import create_redis_client
from app.infrastructure.settings import Settings


@dataclass(frozen=True, slots=True)
class ProviderRegistryEntry:
    """Static registry descriptor for a configured third-party or demo provider."""

    id: str
    capabilities: frozenset[str]
    enabled: bool
    is_demo: bool


@dataclass(slots=True)
class Container:
    """Application dependency container built once per process (API lifespan or worker task)."""

    settings: Settings
    db_engine: AsyncEngine
    session_factory: async_sessionmaker[AsyncSession]
    redis_cache: Redis[str]
    redis_broker: Redis[str]
    providers: tuple[ProviderRegistryEntry, ...]

    async def close(self) -> None:
        """Dispose connection pools on shutdown."""
        await self.redis_cache.close()
        await self.redis_broker.close()
        await self.db_engine.dispose()


def build_container(settings: Settings, *, use_null_pool: bool = False) -> Container:
    """Construct concrete application dependencies from validated Settings."""
    db_engine = create_engine(settings.DATABASE_URL, use_null_pool=use_null_pool)
    session_factory = create_session_factory(db_engine)
    redis_cache = create_redis_client(settings.REDIS_CACHE_URL)
    redis_broker = create_redis_client(settings.REDIS_BROKER_URL)

    providers: list[ProviderRegistryEntry] = []
    if settings.APP_MODE == "demo":
        providers.append(
            ProviderRegistryEntry(
                id="demo",
                capabilities=frozenset({"availability", "pricing", "scoring", "discovery"}),
                enabled=True,
                is_demo=True,
            )
        )
    else:
        # Invariant: demo adapters must never be registered in live mode.
        assert all(not p.is_demo for p in providers), "Demo providers forbidden in live mode."

    return Container(
        settings=settings,
        db_engine=db_engine,
        session_factory=session_factory,
        redis_cache=redis_cache,
        redis_broker=redis_broker,
        providers=tuple(providers),
    )
