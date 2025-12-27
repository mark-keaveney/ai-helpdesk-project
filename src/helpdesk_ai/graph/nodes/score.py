from __future__ import annotations
from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk

def score_node(state: GraphState) -> GraphState:
    audit = list(state.get("audit") or [])
    issue_id = state["IssueId"]
    route = state.get("Route") or {}

    analyst_id = int(route.get("AnalystId"))
    points = 10

    helpdesk.award_points(analyst_id, "TICKET_RESOLVED", points, issue_id)
    helpdesk.increment_profile_xp(analyst_id, points)
    helpdesk.set_issue_status(issue_id, "Resolved", closed=True)

    scoring = {"PointsAwarded": {str(analyst_id): points}, "Method": "Placeholder"}
    audit.append(f"HelpDesk: closed IssueId={issue_id}, points={points}, AnalystId={analyst_id}")
    return {**state, "Scoring": scoring, "audit": audit}
