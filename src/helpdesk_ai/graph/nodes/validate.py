from __future__ import annotations
import logging

from helpdesk_ai.state import GraphState
from helpdesk_ai.data import testmetrics
from helpdesk_ai.utils import now_iso

logger = logging.getLogger(__name__)


def validate_node(state: GraphState) -> GraphState:
    """
    Validate the generated resolution response.

    Checks quality criteria for the suggested response:
    - Response must be at least 40 characters

    Updates TestMetrics if TicketId/RunId are present.

    Args:
        state: Current graph state with Resolution containing SuggestedResponse.

    Returns:
        Updated state with Validation dict containing Passed, Issues, and Score.
    """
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
    """
    Conditional edge: determine next step after validation.

    Returns:
        "score" if validation passed (proceeds to score_node).
        "resolve" if validation failed (retries resolve_node).
    """
    return "score" if (state.get("Validation") or {}).get("Passed") else "resolve"
