"""Async graph runner — executes the compiled graph and yields status events."""

from __future__ import annotations

import asyncio
import uuid
import logging
from typing import Any, AsyncGenerator

from graph.builder import research_graph
from graph.state import AgentState

logger = logging.getLogger(__name__)


def _initial_state(
    query: str,
    depth: str = "quick",
    output_format: str = "pdf",
    domain_constraints: list[str] | None = None,
) -> dict[str, Any]:
    """Build the initial AgentState dict."""
    return {
        "query": query,
        "depth": depth,
        "output_format": output_format,
        "domain_constraints": domain_constraints or [],
        "sub_questions": [],
        "research_plan": "",
        "sources": [],
        "raw_search_results": [],
        "extracted_claims": [],
        "document_summaries": [],
        "synthesis": "",
        "contradictions": [],
        "knowledge_gaps": [],
        "draft_report": "",
        "critique_feedback": "",
        "revision_count": 0,
        "is_approved": False,
        "final_report": "",
        "report_id": str(uuid.uuid4()),
        "messages": [],
        "current_agent": "",
        "agent_status": "Starting research...",
    }


async def run_research(
    query: str,
    depth: str = "quick",
    output_format: str = "pdf",
    domain_constraints: list[str] | None = None,
) -> AsyncGenerator[dict[str, Any], None]:
    """Stream agent status events as the graph executes.

    Yields dicts with shape:
        {"event": "agent_status", "agent": str, "status": str, "data": {...}}
        {"event": "complete", "report_id": str, "final_report": str}
        {"event": "error", "message": str}
    """

    state = _initial_state(query, depth, output_format, domain_constraints)
    report_id = state["report_id"]

    yield {
        "event": "started",
        "report_id": report_id,
        "status": "Research session started",
    }

    try:
        async for event in research_graph.astream(state, stream_mode="updates"):
            for node_name, node_output in event.items():
                agent = node_output.get("current_agent", node_name)
                status = node_output.get("agent_status", f"{agent} completed")

                yield {
                    "event": "agent_status",
                    "agent": agent,
                    "status": status,
                    "report_id": report_id,
                    "data": {
                        k: v
                        for k, v in node_output.items()
                        if k in ("sources", "synthesis", "contradictions", "knowledge_gaps", "draft_report", "is_approved", "revision_count")
                    },
                }

                # If we have a final report, yield it
                if node_output.get("final_report"):
                    yield {
                        "event": "complete",
                        "report_id": report_id,
                        "final_report": node_output["final_report"],
                        "status": "Research complete",
                    }

    except Exception as exc:
        logger.exception("Graph execution failed")
        yield {
            "event": "error",
            "report_id": report_id,
            "message": str(exc),
        }
