"""AgentState — shared typed dict flowing through the LangGraph."""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class SubQuestion(TypedDict):
    question: str
    assigned_agent: str  # "web_search" | "doc_analyst"
    status: str  # "pending" | "done"


class Source(TypedDict):
    title: str
    url: str
    snippet: str
    credibility: float  # 0‑1


class AgentState(TypedDict):
    """Accumulated state passed through every node in the graph."""

    # ── User input ──────────────────────────────────────────────
    query: str
    depth: str  # "quick" | "detailed"
    output_format: str  # "pdf" | "markdown"
    domain_constraints: list[str]

    # ── Orchestrator planning ───────────────────────────────────
    sub_questions: list[SubQuestion]
    research_plan: str

    # ── Search results ──────────────────────────────────────────
    sources: list[Source]
    raw_search_results: list[dict[str, Any]]

    # ── Document analysis ───────────────────────────────────────
    extracted_claims: list[dict[str, Any]]
    document_summaries: list[dict[str, Any]]

    # ── Synthesis ───────────────────────────────────────────────
    synthesis: str
    contradictions: list[dict[str, Any]]
    knowledge_gaps: list[str]

    # ── Writer / Critic loop ────────────────────────────────────
    draft_report: str
    critique_feedback: str
    revision_count: int
    is_approved: bool

    # ── Final output ────────────────────────────────────────────
    final_report: str
    report_id: str

    # ── Agent status (streamed to frontend) ─────────────────────
    messages: Annotated[list[dict[str, Any]], add_messages]
    current_agent: str
    agent_status: str  # human‑readable status line
