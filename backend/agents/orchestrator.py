"""Orchestrator Agent — plans the research strategy and routes sub‑tasks."""

from __future__ import annotations

import json
from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from graph.state import AgentState

SYSTEM_PROMPT = """\
You are the Orchestrator of a multi-agent research system called ResearchMind AI.

Given a user's research query, your job is to:
1. Break it into 3‑5 focused sub-questions.
2. Assign each to "web_search" or "doc_analyst".
3. Produce a brief research plan.

Respond ONLY with valid JSON in this exact schema (no markdown fences):
{
  "sub_questions": [
    {"question": "...", "assigned_agent": "web_search"|"doc_analyst", "status": "pending"}
  ],
  "research_plan": "One‑paragraph strategy summary"
}
"""


async def orchestrator_node(state: AgentState) -> dict:
    """Entry point — decomposes the query into sub‑questions."""

    llm = get_llm(temperature=0.3)

    domain_hint = ""
    if state.get("domain_constraints"):
        domain_hint = f"\nDomain constraints: {', '.join(state['domain_constraints'])}"

    depth = state.get("depth", "quick")
    user_msg = (
        f"Research query: {state['query']}\n"
        f"Depth: {depth}{domain_hint}\n\n"
        "Decompose now."
    )

    response = await llm.ainvoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_msg),
    ])

    try:
        data = json.loads(response.content)
    except json.JSONDecodeError:
        # Fallback: treat the whole query as a single question
        data = {
            "sub_questions": [
                {"question": state["query"], "assigned_agent": "web_search", "status": "pending"}
            ],
            "research_plan": "Single question fallback.",
        }

    return {
        "sub_questions": data["sub_questions"],
        "research_plan": data["research_plan"],
        "current_agent": "orchestrator",
        "agent_status": "Research plan created — dispatching agents",
        "messages": [{"role": "ai", "content": f"Orchestrator planned {len(data['sub_questions'])} sub-questions"}],
    }
