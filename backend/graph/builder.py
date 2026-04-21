"""LangGraph StateGraph construction — wires all agents together."""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from graph.state import AgentState
from agents.orchestrator import orchestrator_node
from agents.web_search import web_search_node
from agents.doc_analyst import doc_analyst_node
from agents.synthesizer import synthesizer_node
from agents.writer import writer_node
from agents.critic import critic_node


def _route_after_critic(state: AgentState) -> str:
    """Conditional edge: loop back to writer or finish."""
    if state.get("is_approved"):
        return "end"
    return "writer"


def build_graph() -> StateGraph:
    """Construct and compile the research pipeline graph.

    Flow:
        orchestrator
            ↓
        web_search ─┐
        doc_analyst ─┤  (parallel fan‑out)
            ↓        ↓
        synthesizer
            ↓
        writer ⇄ critic  (up to 2 revision loops)
            ↓
          END
    """

    graph = StateGraph(AgentState)

    # ── Nodes ───────────────────────────────────────────────────
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("doc_analyst", doc_analyst_node)
    graph.add_node("synthesizer", synthesizer_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)

    # ── Edges ───────────────────────────────────────────────────
    graph.set_entry_point("orchestrator")

    # Parallel fan-out: orchestrator → [web_search, doc_analyst]
    graph.add_edge("orchestrator", "web_search")
    graph.add_edge("orchestrator", "doc_analyst")

    # Both converge into synthesizer
    graph.add_edge("web_search", "synthesizer")
    graph.add_edge("doc_analyst", "synthesizer")

    # Synthesizer → Writer → Critic
    graph.add_edge("synthesizer", "writer")
    graph.add_edge("writer", "critic")

    # Critic conditionally loops back to writer or ends
    graph.add_conditional_edges(
        "critic",
        _route_after_critic,
        {"writer": "writer", "end": END},
    )

    return graph.compile()


# Singleton compiled graph
research_graph = build_graph()
