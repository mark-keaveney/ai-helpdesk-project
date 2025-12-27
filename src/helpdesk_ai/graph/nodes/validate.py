from __future__ import annotations
from datetime import datetime, timezone
from helpdesk_ai.state import GraphState
from helpdesk_ai.data import testmetrics

ISO = "%Y-%m-%dT%H:%M:%SZ"
def now_iso() -> str:
    return datetime.now(timezone.utc).strftime(ISO)

def validate_node(state: GraphState) -> GraphState:
    audit = list(state.get("audit") or [])
    resp = ((state.get("Resolution") or {}).get("SuggestedResponse") or "").strip()

    issues = []
    if len(resp) < 40:
        issues.append("Draft response too short.")
    passed = len(issues) == 0
    score = 1.0 if passed else 0.5

    validation = {"Passed": passed, "Issues": issues, "Score": score}
    audit.append(f"Validate: passed={passed}")

    ticket_id = state.get("TicketId")
    run_id = state.get("RunId")
    if ticket_id and run_id:
        testmetrics.upsert_proposed_metrics(run_id, ticket_id, {"TriageCompletedAt": now_iso()})
        audit.append("TestMetrics: updated ProposedMetrics")

    return {**state, "Validation": validation, "audit": audit}

def validation_decision(state: GraphState) -> str:
    return "score" if (state.get("Validation") or {}).get("Passed") else "resolve"
