from __future__ import annotations
from langgraph.graph import END, StateGraph
from helpdesk_ai.state import GraphState
from helpdesk_ai.graph.nodes.triage import triage_node
from helpdesk_ai.graph.nodes.route import route_node, route_decision
from helpdesk_ai.graph.nodes.resolve import resolve_node
from helpdesk_ai.graph.nodes.validate import validate_node, validation_decision
from helpdesk_ai.graph.nodes.score import score_node

def build_graph():
    """
    Build the helpdesk support agent graph.

    Purpose:
        Automated triage, routing, resolution, validation, and scoring
        of helpdesk tickets with AI-assisted decision making.

    Graph Flow:
        triage -> route -> [resolve | END(handoff)]
                           resolve -> validate -> [score | resolve(retry)]
                                                   score -> END

    Entry Point:
        triage: Categorizes and prioritizes the issue.

    Conditional Edges:
        - route_decision: Routes to 'resolve' for AI handling, or END for handoff
          (P1 incidents, Access requests go to human teams).
        - validation_decision: Proceeds to 'score' if validation passes,
          otherwise loops back to 'resolve' for retry.

    Inputs (in state):
        RawDescription (required): User's issue description text.
        TicketId (optional): External ID for test metrics tracking.

    Outputs (in state):
        IssueId: Created issue identifier.
        Triage: Category, Priority, ConfidenceScore.
        Route: ResolverGroupId, AnalystId, Reason.
        Resolution: SuggestedResponse, Steps.
        Validation: Passed, Issues, Score.
        Scoring: PointsAwarded, Method.
        audit: List of operations performed.

    Returns:
        Compiled LangGraph application ready for invoke().
    """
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
