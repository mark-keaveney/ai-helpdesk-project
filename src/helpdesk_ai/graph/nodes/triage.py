from __future__ import annotations
import json
import logging

from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk, testmetrics
from helpdesk_ai.settings import settings
from helpdesk_ai.utils import now_iso

logger = logging.getLogger(__name__)


def triage_node(state: GraphState) -> GraphState:
    """
    Classify and prioritize the helpdesk issue.

    Creates a new Issue in the HelpDesk DB if IssueId is not provided.
    Categorizes the issue based on keywords (Access vs Incident) and
    assigns priority (P1 for outages, P3 otherwise).

    Logs the AI classification decision and optionally writes to TestMetrics
    if TicketId is provided for experiment tracking.

    Args:
        state: Current graph state with RawDescription.

    Returns:
        Updated state with IssueId, Triage dict, and audit trail.
    """
    audit = list(state.get("audit") or [])
    raw = (state.get("RawDescription") or "").strip() or "(no description)"

    issue_id = state.get("IssueId")
    if not issue_id:
        issue_id = helpdesk.create_issue(description=raw, status="New")
        audit.append(f"HelpDesk: Created IssueId={issue_id}")

    text = raw.lower()
    category = "Access" if ("mfa" in text or "password" in text) else "Incident"
    priority = "P1" if ("outage" in text or "down" in text) else "P3"
    confidence = 0.65

    triage = {"Category": category, "Priority": priority, "ConfidenceScore": confidence, "ModelVersion": settings.ModelVersion}

    decision_id = helpdesk.log_ai_decision(
        issue_id=issue_id,
        decision_type="CLASSIFICATION",
        suggested_value=json.dumps({"Category": category, "Priority": priority}),
        confidence=confidence,
        model_version=settings.ModelVersion,
        is_accepted=True,
    )
    audit.append(f"HelpDesk: AiDecisionLog(CLASSIFICATION) DecisionId={decision_id}")

    ticket_id = state.get("TicketId")
    if ticket_id:
        run_id = testmetrics.ensure_run(state.get("RunId"), "LangGraph POC Run", settings.ModelVersion, settings.PolicyVersion)
        testmetrics.upsert_ticket({"TicketId": ticket_id, "SourceChannel": "Email", "CreatedAt": now_iso(), "IsAnonymised": True})
        testmetrics.upsert_proposed_outcome(run_id, ticket_id, {
            "PredictedCategory": category,
            "PredictedPriority": priority,
            "ConfidenceScore": confidence,
            "RecommendedActionsJson": "[]",
            "ExplanationTraceJson": json.dumps({"triage": triage}),
        })
        testmetrics.upsert_proposed_metrics(run_id, ticket_id, {"TriageCompletedAt": now_iso()})
        audit.append(f"TestMetrics: wrote proposed rows for TicketId={ticket_id}, RunId={run_id}")
        state["RunId"] = run_id

    return {**state, "IssueId": issue_id, "Triage": triage, "audit": audit}
