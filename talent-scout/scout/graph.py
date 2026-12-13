"""The flowchart: nodes, edges and the two routing decisions."""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from . import nodes
from .state import ScoutState


def build_graph():
    g = StateGraph(ScoutState)
    g.add_node("assess", nodes.assess)
    g.add_node("ask_user", nodes.ask_user)
    g.add_node("plan_search", nodes.plan_search)
    g.add_node("fetch", nodes.fetch)
    g.add_node("broaden", nodes.broaden)
    g.add_node("analyse_batch", nodes.analyse_batch)
    g.add_node("write_brief", nodes.write_brief)

    g.add_edge(START, "assess")
    g.add_conditional_edges("assess", nodes.route_clarity, ["ask_user", "plan_search"])
    g.add_edge("ask_user", "assess")          # re-check the answers
    g.add_edge("plan_search", "fetch")
    g.add_conditional_edges("fetch", nodes.route_postings,
                            ["broaden", "analyse_batch", "write_brief"])
    g.add_edge("broaden", "fetch")
    g.add_edge("analyse_batch", "write_brief")  # waits for all batches
    g.add_edge("write_brief", END)
    return g.compile(checkpointer=MemorySaver())
