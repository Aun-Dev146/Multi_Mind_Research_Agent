"""Synthesis Agent — merges findings, detects contradictions, flags gaps."""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from graph.state import AgentState

SYNTHESIS_PROMPT = """\
You are a Research Synthesis Agent. You receive extracted claims, statistics, quotes, and document summaries from multiple sources about a research topic.

Your job:
1. Build a coherent unified synthesis of all findings.
2. Identify CONTRADICTIONS between sources (at least flag any you find).
3. Note KNOWLEDGE GAPS — important aspects of the topic not covered.

Respond ONLY with valid JSON (no markdown fences):
{
  "synthesis": "Multi-paragraph synthesized narrative...",
  "contradictions": [
    {"claim_a": "...", "source_a": "...", "claim_b": "...", "source_b": "...", "explanation": "..."}
  ],
  "knowledge_gaps": ["Gap 1", "Gap 2"]
}
"""


async def synthesizer_node(state: AgentState) -> dict:
    """Merge all gathered data into a unified synthesis."""

    llm = get_llm(temperature=0.2)

    # Build context for the LLM
    claims_text = json.dumps(state.get("extracted_claims", [])[:30], indent=1)
    summaries_text = json.dumps(state.get("document_summaries", [])[:10], indent=1)
    sources_text = json.dumps(
        [{"title": s.get("title"), "url": s.get("url"), "snippet": s.get("snippet", "")[:200]}
         for s in state.get("sources", [])[:15]],
        indent=1,
    )

    user_msg = (
        f"Original research query: {state['query']}\n\n"
        f"Research plan: {state.get('research_plan', '')}\n\n"
        f"Extracted claims:\n{claims_text}\n\n"
        f"Document summaries:\n{summaries_text}\n\n"
        f"Source list:\n{sources_text}\n\n"
        "Synthesize now."
    )

    response = await llm.ainvoke([
        SystemMessage(content=SYNTHESIS_PROMPT),
        HumanMessage(content=user_msg),
    ])

    try:
        data = json.loads(response.content)
    except json.JSONDecodeError:
        data = {
            "synthesis": response.content,
            "contradictions": [],
            "knowledge_gaps": [],
        }

    return {
        "synthesis": data["synthesis"],
        "contradictions": data.get("contradictions", []),
        "knowledge_gaps": data.get("knowledge_gaps", []),
        "current_agent": "synthesizer",
        "agent_status": f"Synthesis complete — {len(data.get('contradictions', []))} contradictions found",
        "messages": [{"role": "ai", "content": "Synthesis agent merged all findings"}],
    }
