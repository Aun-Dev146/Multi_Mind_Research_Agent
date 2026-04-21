"""Supabase client & helper functions."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from config import settings

logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        from supabase import create_client

        _client = create_client(settings.supabase_url, settings.supabase_key)
    return _client


async def save_report(
    report_id: str,
    query: str,
    final_report: str,
    sources: list[dict[str, Any]],
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Persist a completed report to Supabase."""
    try:
        client = _get_client()
        data = {
            "id": report_id,
            "query": query,
            "report": final_report,
            "sources": sources,
            "metadata": metadata or {},
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        result = client.table("reports").insert(data).execute()
        return result.data[0] if result.data else None
    except Exception as exc:
        logger.error("Failed to save report %s: %s", report_id, exc)
        return None


async def get_report(report_id: str) -> dict[str, Any] | None:
    """Fetch a single report by ID."""
    try:
        client = _get_client()
        result = client.table("reports").select("*").eq("id", report_id).single().execute()
        return result.data
    except Exception as exc:
        logger.error("Failed to fetch report %s: %s", report_id, exc)
        return None


async def list_reports(limit: int = 20, offset: int = 0) -> list[dict[str, Any]]:
    """List recent reports, newest first."""
    try:
        client = _get_client()
        result = (
            client.table("reports")
            .select("id, query, created_at, metadata")
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return result.data or []
    except Exception as exc:
        logger.error("Failed to list reports: %s", exc)
        return []
