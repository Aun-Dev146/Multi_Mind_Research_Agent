"""Web Search Agent — queries Tavily (primary) with DuckDuckGo fallback."""

from __future__ import annotations

import logging
from typing import Any

from config import settings
from graph.state import AgentState

logger = logging.getLogger(__name__)


async def _tavily_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Call Tavily search API."""
    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.tavily_api_key)
    try:
        resp = client.search(query=query, max_results=max_results, search_depth="advanced")
        return [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "snippet": r.get("content", ""),
                "credibility": r.get("score", 0.5),
            }
            for r in resp.get("results", [])
        ]
    except Exception as exc:
        logger.warning("Tavily failed (%s), falling back to DuckDuckGo", exc)
        return []


async def _ddg_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """DuckDuckGo fallback."""
    from duckduckgo_search import DDGS

    results: list[dict[str, Any]] = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append(
                    {
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", ""),
                        "credibility": 0.5,
                    }
                )
    except Exception as exc:
        logger.error("DuckDuckGo also failed: %s", exc)
    return results


def _deduplicate(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen_urls: set[str] = set()
    unique: list[dict[str, Any]] = []
    for s in sources:
        if s["url"] not in seen_urls:
            seen_urls.add(s["url"])
            unique.append(s)
    return unique


async def web_search_node(state: AgentState) -> dict:
    """Run search queries for all pending web_search sub‑questions."""

    sub_qs = [q for q in state.get("sub_questions", []) if q["assigned_agent"] == "web_search"]
    max_per_query = 5 if state.get("depth") == "quick" else 10

    all_sources: list[dict[str, Any]] = list(state.get("sources", []))
    raw_results: list[dict[str, Any]] = list(state.get("raw_search_results", []))

    for sq in sub_qs:
        results = await _tavily_search(sq["question"], max_results=max_per_query)
        if not results:
            results = await _ddg_search(sq["question"], max_results=max_per_query)

        raw_results.extend(results)
        all_sources.extend(results)
        sq["status"] = "done"

    all_sources = _deduplicate(all_sources)

    return {
        "sources": all_sources,
        "raw_search_results": raw_results,
        "sub_questions": state.get("sub_questions", []),
        "current_agent": "web_search",
        "agent_status": f"Found {len(all_sources)} unique sources",
        "messages": [{"role": "ai", "content": f"Web search collected {len(all_sources)} sources"}],
    }
