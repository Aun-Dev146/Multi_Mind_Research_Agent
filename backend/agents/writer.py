"""Writer Agent — produces a structured markdown report with citations."""

from __future__ import annotations

import json

from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from graph.state import AgentState

WRITER_PROMPT = """\
You are a professional research report Writer Agent. Using the synthesis, sources, and extracted data provided, produce a **well-structured Markdown report**.

Report structure:
1. **Executive Summary** — 2-3 paragraph overview
2. **Introduction** — context and scope
3. **Key Findings** — organized by theme/sub-question, with inline citations [Source Title](URL)
4. **Analysis** — deeper interpretation of findings
5. **Contradictions & Debates** — if any were identified
6. **Knowledge Gaps** — areas needing further research
7. **Conclusion** — final synthesis
8. **References** — numbered list of all sources cited

Rules:
- Every factual claim MUST have a citation in [Title](URL) format
- Use statistics and quotes where available
- Be objective and academic in tone
- If critique feedback is provided, address ALL points raised

Output the complete Markdown report (no JSON wrapper, just raw Markdown).
"""


async def writer_node(state: AgentState) -> dict:
    """Draft (or revise) the research report in Markdown."""

    llm = get_llm(temperature=0.3)

    sources_for_citation = [
        f"- [{s.get('title', 'Source')}]({s.get('url', '')}): {s.get('snippet', '')[:150]}"
        for s in state.get("sources", [])[:20]
    ]

    context_parts = [
        f"Research query: {state['query']}",
        f"Depth: {state.get('depth', 'quick')}",
        f"\nResearch plan:\n{state.get('research_plan', '')}",
        f"\nSynthesis:\n{state.get('synthesis', '')}",
        f"\nContradictions:\n{json.dumps(state.get('contradictions', []), indent=1)}",
        f"\nKnowledge gaps:\n{json.dumps(state.get('knowledge_gaps', []), indent=1)}",
        f"\nAvailable sources for citation:\n" + "\n".join(sources_for_citation),
    ]

    # If we're in a revision cycle, append critic feedback
    if state.get("critique_feedback"):
        context_parts.append(
            f"\n⚠️ CRITIC FEEDBACK (you MUST address these points):\n{state['critique_feedback']}"
        )
        context_parts.append(
            f"\nPrevious draft (revise, don't start from scratch):\n{state.get('draft_report', '')[:3000]}"
        )

    user_msg = "\n".join(context_parts)

    response = await llm.ainvoke([
        SystemMessage(content=WRITER_PROMPT),
        HumanMessage(content=user_msg),
    ])

    revision_count = state.get("revision_count", 0)
    if state.get("critique_feedback"):
        revision_count += 1

    return {
        "draft_report": response.content,
        "revision_count": revision_count,
        "current_agent": "writer",
        "agent_status": f"Draft {'revised' if revision_count > 0 else 'created'} (revision {revision_count})",
        "messages": [{"role": "ai", "content": f"Writer produced draft (revision {revision_count})"}],
    }
