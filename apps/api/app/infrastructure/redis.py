"""Redis client factories for split cache and broker instances."""

from __future__ import annotations

from redis.asyncio import Redis


def create_redis_client(url: str) -> Redis[str]:
    """Create an async Redis client with decode_responses enabled."""
    return Redis.from_url(url, decode_responses=True)
