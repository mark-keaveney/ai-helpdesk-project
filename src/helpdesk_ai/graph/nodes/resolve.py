from __future__ import annotations
import logging

from helpdesk_ai.state import GraphState
from helpdesk_ai.data import helpdesk
from helpdesk_ai.prompts import DEFAULT_RESPONSE, DEFAULT_STEPS

logger = logging.getLogger(__name__)


def resolve_node(state: GraphState) -> GraphState:
    """
    Generate a resolution response for the issue.

    Sets the issue status to InProgress and creates a suggested response
    with action steps for the analyst to follow.

    Args:
        state: Current graph state with IssueId.

    Returns:
        Updated state with Resolution dict containing SuggestedResponse and Steps.
    """
    audit = list(state.get("audit") or [])
    issue_id = state["IssueId"]

    helpdesk.set_issue_status(issue_id, "InProgress")
    resolution = {
        "SuggestedResponse": DEFAULT_RESPONSE,
        "Steps": list(DEFAULT_STEPS),
    }
    audit.append("HelpDesk: Issue status -> InProgress")
    logger.info(f"Generated resolution for issue {issue_id}")

    return {**state, "Resolution": resolution, "audit": audit}
