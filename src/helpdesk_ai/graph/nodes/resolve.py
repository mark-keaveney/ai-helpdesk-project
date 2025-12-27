from __future__ import annotations
from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk

def resolve_node(state: GraphState) -> GraphState:
    audit = list(state.get("audit") or [])
    issue_id = state["IssueId"]

    helpdesk.set_issue_status(issue_id, "InProgress")
    resolution = {
        "SuggestedResponse": "Hi — thanks for reporting this. Please try X then Y. If it persists, share logs/time window.",
        "Steps": ["Check status", "Collect logs", "Apply runbook", "Escalate with evidence if needed"],
    }
    audit.append("HelpDesk: Issue status -> InProgress")
    return {**state, "Resolution": resolution, "audit": audit}
