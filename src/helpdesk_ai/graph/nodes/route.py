from __future__ import annotations
import json
import logging

from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk, testmetrics
from helpdesk_ai.settings import settings

logger = logging.getLogger(__name__)


def route_node(state: GraphState) -> GraphState:
    """
    Route the issue to the appropriate resolver group.

    Determines routing based on triage results:
    - P1 priority -> MajorIncident team (handoff)
    - Access category -> ServiceDesk (handoff)
    - Other -> AIResolver (continue to resolve)

    Creates an IssueAssignment record and logs the AI routing decision.

    Args:
        state: Current graph state with IssueId and Triage.

    Returns:
        Updated state with Route dict containing ResolverGroupId,
        AnalystId, Reason, and ConfidenceScore.
    """
    audit = list(state.get("audit") or [])
    issue_id = state["IssueId"]
    triage = state.get("Triage") or {}

    category = triage.get("Category", "Other")
    priority = triage.get("Priority", "P4")

    if priority == "P1":
        resolver_group = "MajorIncident"
        reason = "P1 escalation"
    elif category == "Access":
        resolver_group = "ServiceDesk"
        reason = "Access handled by Service Desk"
    else:
        resolver_group = "AIResolver"
        reason = "Eligible for AI assisted resolution"

    analyst_id = helpdesk.get_active_analyst_for_demo()
    route_conf = 0.60

    decision_id = helpdesk.log_ai_decision(
        issue_id=issue_id,
        decision_type="ROUTING",
        suggested_value=json.dumps({"ResolverGroupId": resolver_group, "AnalystId": analyst_id}),
        confidence=route_conf,
        model_version=settings.ModelVersion,
        is_accepted=True,
    )
    assignment_id = helpdesk.create_assignment(issue_id=issue_id, analyst_id=analyst_id, assigned_by_ai=True, reason=reason, status="Active")

    audit.append(f"HelpDesk: AiDecisionLog(ROUTING) DecisionId={decision_id}")
    audit.append(f"HelpDesk: IssueAssignment AssignmentId={assignment_id}")

    route = {"ResolverGroupId": resolver_group, "AnalystId": analyst_id, "Reason": reason, "ConfidenceScore": route_conf}

    ticket_id = state.get("TicketId")
    run_id = state.get("RunId")
    if ticket_id and run_id:
        testmetrics.upsert_proposed_outcome(run_id, ticket_id, {
            "PredictedCategory": triage.get("Category"),
            "PredictedPriority": triage.get("Priority"),
            "PredictedResolverGroupId": resolver_group,
            "PredictedAssigneeId": str(analyst_id),
            "ConfidenceScore": triage.get("ConfidenceScore"),
            "RecommendedActionsJson": "[]",
            "ExplanationTraceJson": json.dumps({"route": route}),
        })
        audit.append("TestMetrics: updated ProposedOutcome routing fields")

    return {**state, "Route": route, "audit": audit}

def route_decision(state: GraphState) -> str:
    """
    Conditional edge: determine next step after routing.

    Returns:
        "handoff" if routed to ServiceDesk or MajorIncident (ends graph).
        "resolve" if routed to AIResolver (continues to resolve_node).
    """
    rg = (state.get("Route") or {}).get("ResolverGroupId", "Unknown")
    return "handoff" if rg in ("ServiceDesk", "MajorIncident") else "resolve"
