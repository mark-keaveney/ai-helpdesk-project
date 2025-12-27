from __future__ import annotations
from langgraph.graph import END, StateGraph
from helpdesk_ai.state import GraphState
from helpdesk_ai.graph.nodes.triage import triage_node
from helpdesk_ai.graph.nodes.route import route_node, route_decision
from helpdesk_ai.graph.nodes.resolve import resolve_node
from helpdesk_ai.graph.nodes.validate import validate_node, validation_decision
from helpdesk_ai.graph.nodes.score import score_node

def build_graph():
    g = StateGraph(GraphState)
    g.add_node("triage", triage_node)
    g.add_node("route", route_node)
    g.add_node("resolve", resolve_node)
    g.add_node("validate", validate_node)
    g.add_node("score", score_node)

    g.set_entry_point("triage")
    g.add_edge("triage", "route")
    g.add_conditional_edges("route", route_decision, {"resolve": "resolve", "handoff": END})
    g.add_edge("resolve", "validate")
    g.add_conditional_edges("validate", validation_decision, {"score": "score", "resolve": "resolve"})
    g.add_edge("score", END)

    return g.compile()
