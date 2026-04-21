"""Research API routes — POST /research, GET /stream/{id}."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException
from sse_starlette.sse import EventSourceResponse

from db.models import ResearchRequest, ResearchResponse
from graph.runner import run_research
from api.streaming import event_stream
from db.supabase_client import save_report
from cache.redis_client import cache_state, publish_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/research", tags=["research"])

# In-memory store for active streams (keyed by report_id)
_active_streams: dict[str, asyncio.Queue] = {}


async def _run_and_broadcast(
    query: str,
    depth: str,
    output_format: str,
    domain_constraints: list[str],
    report_id: str,
) -> None:
    """Background task: run the graph and push events to the queue + Redis."""
    queue = _active_streams.get(report_id)

    final_report = ""
    all_sources: list[dict[str, Any]] = []

    try:
        async for event in run_research(query, depth, output_format, domain_constraints):
            # Inject report_id
            event["report_id"] = report_id

            if queue:
                await queue.put(event)
            await publish_event(report_id, event)
            await cache_state(report_id, event.get("data", {}))

            if event.get("event") == "complete":
                final_report = event.get("final_report", "")
            if "sources" in event.get("data", {}):
                all_sources = event["data"]["sources"]

    except Exception as exc:
        logger.exception("Research pipeline failed")
        err_event = {"event": "error", "report_id": report_id, "message": str(exc)}
        if queue:
            await queue.put(err_event)
    finally:
        # Signal stream end
        if queue:
            await queue.put(None)

        # Persist to Supabase
        if final_report:
            await save_report(
                report_id=report_id,
                query=query,
                final_report=final_report,
                sources=all_sources,
                metadata={"depth": depth, "format": output_format},
            )

        # Cleanup
        _active_streams.pop(report_id, None)


@router.post("/", response_model=ResearchResponse)
async def start_research(req: ResearchRequest, bg: BackgroundTasks):
    """Start a new research session. Returns report_id for streaming."""
    import uuid

    report_id = str(uuid.uuid4())
    queue: asyncio.Queue = asyncio.Queue()
    _active_streams[report_id] = queue

    bg.add_task(
        _run_and_broadcast,
        req.query,
        req.depth,
        req.output_format,
        req.domain_constraints,
        report_id,
    )

    return ResearchResponse(
        report_id=report_id,
        status="started",
        message="Research session started. Connect to /research/stream/{id} for live updates.",
    )


@router.get("/stream/{report_id}")
async def stream_research(report_id: str):
    """SSE endpoint — streams real-time agent status events."""
    queue = _active_streams.get(report_id)
    if queue is None:
        raise HTTPException(status_code=404, detail="Research session not found or already completed")

    async def _generate():
        while True:
            event = await queue.get()
            if event is None:
                break
            yield event

    return EventSourceResponse(event_stream(_generate()))
