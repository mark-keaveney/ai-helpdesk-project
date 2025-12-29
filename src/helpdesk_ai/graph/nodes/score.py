from __future__ import annotations
import logging

from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk

logger = logging.getLogger(__name__)


def score_node(state: GraphState) -> GraphState:
    """
    Award gamification points and close the resolved issue.

    Reads AnalystId from Route, awards points for ticket resolution,
    increments the analyst's XP profile, and marks the issue as Resolved.

    Args:
        state: Current graph state with Route containing AnalystId.

    Returns:
        Updated state with Scoring dict and audit trail.
        On error, returns state with error message in errors list.
    """
    audit = list(state.get("audit") or [])
    errors = list(state.get("errors") or [])
    issue_id = state.get("IssueId")
    route = state.get("Route") or {}

    # Validate required fields
    if issue_id is None:
        error_msg = "score_node: Missing IssueId in state"
        logger.error(error_msg)
        errors.append(error_msg)
        return {**state, "errors": errors, "audit": audit}

    analyst_id_raw = route.get("AnalystId")
    if analyst_id_raw is None:
        error_msg = "score_node: Missing AnalystId in Route"
        logger.error(error_msg)
        errors.append(error_msg)
        return {**state, "errors": errors, "audit": audit}

    try:
        analyst_id = int(analyst_id_raw)
    except (ValueError, TypeError) as e:
        error_msg = f"score_node: Invalid AnalystId '{analyst_id_raw}': {e}"
        logger.error(error_msg)
        errors.append(error_msg)
        return {**state, "errors": errors, "audit": audit}

    points = 10

    helpdesk.award_points(analyst_id, "TICKET_RESOLVED", points, issue_id)
    helpdesk.increment_profile_xp(analyst_id, points)
    helpdesk.set_issue_status(issue_id, "Resolved", closed=True)

    scoring = {"PointsAwarded": {str(analyst_id): points}, "Method": "Placeholder"}
    audit.append(f"HelpDesk: closed IssueId={issue_id}, points={points}, AnalystId={analyst_id}")
    logger.info(f"Scored issue {issue_id}: {points} points to analyst {analyst_id}")

    return {**state, "Scoring": scoring, "audit": audit}
