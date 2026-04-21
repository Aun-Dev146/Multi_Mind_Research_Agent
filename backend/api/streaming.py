"""SSE streaming utilities for real-time agent status."""

from __future__ import annotations

import asyncio
import json
from typing import Any, AsyncGenerator


async def format_sse_event(event: dict[str, Any]) -> str:
    """Format a dict as an SSE event string."""
    event_type = event.get("event", "message")
    data = json.dumps(event, default=str)
    return f"event: {event_type}\ndata: {data}\n\n"


async def event_stream(
    events: AsyncGenerator[dict[str, Any], None],
) -> AsyncGenerator[str, None]:
    """Convert an async generator of event dicts into SSE formatted strings."""
    try:
        async for event in events:
            yield await format_sse_event(event)
            # Small delay for rate limiting on free tier
            await asyncio.sleep(0.1)
    except asyncio.CancelledError:
        yield await format_sse_event({"event": "cancelled", "message": "Stream cancelled"})
    finally:
        yield await format_sse_event({"event": "done", "message": "Stream ended"})
