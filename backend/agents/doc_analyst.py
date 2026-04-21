"""Document Analyst Agent — extracts claims, stats, and quotes from URLs/PDFs."""

from __future__ import annotations

import json
import logging
from typing import Any

from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from graph.state import AgentState

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """\
You are a Document Analyst. Given raw source material, extract:
1. Key claims (with source attribution)
2. Important statistics or data points
3. Notable quotes

Respond ONLY with valid JSON (no markdown fences):
{
  "claims": [{"claim": "...", "source": "...", "confidence": 0.0-1.0}],
  "statistics": [{"stat": "...", "source": "..."}],
  "quotes": [{"quote": "...", "author": "...", "source": "..."}],
  "summary": "2-3 sentence summary of the document"
}
"""


async def _load_url_content(url: str) -> str:
    """Load and extract text from a URL."""
    try:
        from langchain_community.document_loaders import WebBaseLoader

        loader = WebBaseLoader([url])
        docs = loader.load()
        return "\n".join(d.page_content[:3000] for d in docs)
    except Exception as exc:
        logger.warning("Failed to load URL %s: %s", url, exc)
        return ""


async def doc_analyst_node(state: AgentState) -> dict:
    """Analyse source documents for claims, stats, and quotes."""

    llm = get_llm(temperature=0.1)
    sources = state.get("sources", [])
    existing_claims: list[dict[str, Any]] = list(state.get("extracted_claims", []))
    doc_summaries: list[dict[str, Any]] = list(state.get("document_summaries", []))

    # Process top sources (limit to avoid rate limits on free tier)
    sources_to_process = sources[:8]

    for source in sources_to_process:
        content = source.get("snippet", "")
        if len(content) < 100 and source.get("url"):
            loaded = await _load_url_content(source["url"])
            if loaded:
                content = loaded[:4000]

        if not content:
            continue

        try:
            response = await llm.ainvoke([
                SystemMessage(content=EXTRACTION_PROMPT),
                HumanMessage(content=f"Source: {source.get('title', 'Unknown')}\nURL: {source.get('url', '')}\n\nContent:\n{content}"),
            ])
            data = json.loads(response.content)
            existing_claims.extend(data.get("claims", []))
            doc_summaries.append({
                "source": source.get("title", ""),
                "url": source.get("url", ""),
                "summary": data.get("summary", ""),
                "statistics": data.get("statistics", []),
                "quotes": data.get("quotes", []),
            })
        except Exception as exc:
            logger.warning("Analysis failed for %s: %s", source.get("url"), exc)

    return {
        "extracted_claims": existing_claims,
        "document_summaries": doc_summaries,
        "current_agent": "doc_analyst",
        "agent_status": f"Analysed {len(doc_summaries)} documents, extracted {len(existing_claims)} claims",
        "messages": [{"role": "ai", "content": f"Document analyst processed {len(doc_summaries)} sources"}],
    }
