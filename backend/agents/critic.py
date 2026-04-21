"""Critic Agent — reviews the draft and approves or sends it back."""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from graph.state import AgentState

CRITIC_PROMPT = """\
You are a research report Critic Agent. Review the draft report for:
1. **Factual gaps** — claims without citations or unsupported assertions
2. **Logical errors** — non-sequiturs, contradictory statements
3. **Missing citations** — statements that need a source reference
4. **Structural issues** — missing sections, poor flow
5. **Completeness** — does it adequately address the original query?

Respond ONLY with valid JSON (no markdown fences):
{
  "approved": true|false,
  "score": 0-10,
  "feedback": "Detailed feedback if not approved. Empty string if approved.",
  "issues": [
    {"type": "factual_gap|logical_error|missing_citation|structural|completeness", "description": "...", "location": "section name or quote"}
  ]
}

Be strict but fair. Approve if score >= 7 and no critical issues. Always approve on the second revision to avoid infinite loops.
"""


async def critic_node(state: AgentState) -> dict:
    """Review the draft and decide whether to approve or request revision."""

    llm = get_llm(temperature=0.1)

    revision_count = state.get("revision_count", 0)

    # Force approval after 2 revisions
    if revision_count >= 2:
        return {
            "is_approved": True,
            "critique_feedback": "",
            "final_report": state.get("draft_report", ""),
            "current_agent": "critic",
            "agent_status": "Maximum revisions reached — report approved",
            "messages": [{"role": "ai", "content": "Critic: max revisions reached, auto-approved"}],
        }

    user_msg = (
        f"Original query: {state['query']}\n\n"
        f"Revision number: {revision_count}\n\n"
        f"Draft report:\n{state.get('draft_report', '')}"
    )

    response = await llm.ainvoke([
        SystemMessage(content=CRITIC_PROMPT),
        HumanMessage(content=user_msg),
    ])

    try:
        data = json.loads(response.content)
    except json.JSONDecodeError:
        # If we can't parse, approve
        data = {"approved": True, "score": 7, "feedback": "", "issues": []}

    approved = data.get("approved", False) or data.get("score", 0) >= 7

    result: dict = {
        "is_approved": approved,
        "current_agent": "critic",
        "messages": [{"role": "ai", "content": f"Critic review: score {data.get('score', '?')}/10, {'approved' if approved else 'revision needed'}"}],
    }

    if approved:
        result["critique_feedback"] = ""
        result["final_report"] = state.get("draft_report", "")
        result["agent_status"] = f"Report approved (score: {data.get('score', '?')}/10)"
    else:
        result["critique_feedback"] = data.get("feedback", "Please improve the report.")
        result["agent_status"] = f"Revision requested (score: {data.get('score', '?')}/10)"

    return result
