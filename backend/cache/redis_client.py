"""Redis cache for agent state between SSE reconnects."""

from __future__ import annotations

import json
import logging
from typing import Any

import redis.asyncio as aioredis

from config import settings

logger = logging.getLogger(__name__)

_pool: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _pool
    if _pool is None:
        _pool = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _pool


async def cache_state(report_id: str, state: dict[str, Any], ttl: int = 3600) -> None:
    """Cache current agent state for an ongoing research session."""
    try:
        r = await get_redis()
        # Only cache serializable parts
        safe = {k: v for k, v in state.items() if k != "messages"}
        await r.setex(f"research:{report_id}", ttl, json.dumps(safe, default=str))
    except Exception as exc:
        logger.warning("Redis cache_state failed: %s", exc)


async def get_cached_state(report_id: str) -> dict[str, Any] | None:
    """Retrieve cached state for SSE reconnection."""
    try:
        r = await get_redis()
        raw = await r.get(f"research:{report_id}")
        return json.loads(raw) if raw else None
    except Exception as exc:
        logger.warning("Redis get_cached_state failed: %s", exc)
        return None


async def publish_event(report_id: str, event: dict[str, Any]) -> None:
    """Publish an SSE event via Redis pub/sub."""
    try:
        r = await get_redis()
        await r.publish(f"events:{report_id}", json.dumps(event, default=str))
    except Exception as exc:
        logger.warning("Redis publish failed: %s", exc)
