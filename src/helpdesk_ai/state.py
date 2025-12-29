from __future__ import annotations
from typing import Any, Dict, List, TypedDict


class GraphState(TypedDict, total=False):
    """
    State for the helpdesk support agent graph.

    Required fields:
        RawDescription: The user's issue description text.

    Optional input fields:
        IssueId: Existing issue ID (if resuming). Created by triage_node if not provided.
        TicketId: External ticket ID for test metrics tracking.
        RunId: Test metrics run identifier.

    Populated by nodes:
        Triage: Dict with Category, Priority, ConfidenceScore, ModelVersion (from triage_node).
        Route: Dict with ResolverGroupId, AnalystId, Reason, ConfidenceScore (from route_node).
        Resolution: Dict with SuggestedResponse, Steps (from resolve_node).
        Validation: Dict with Passed, Issues, Score (from validate_node).
        Scoring: Dict with PointsAwarded, Method (from score_node).

    Tracking fields:
        audit: List of operations performed (for debugging/observability).
        errors: List of error messages encountered during processing.
    """

    # Input fields
    IssueId: int
    RawDescription: str
    CurrentStatus: str

    # Test metrics tracking
    TicketId: str
    RunId: str

    # Node outputs
    Triage: Dict[str, Any]
    Route: Dict[str, Any]
    Resolution: Dict[str, Any]
    Validation: Dict[str, Any]
    Scoring: Dict[str, Any]

    # Tracking
    audit: List[str]
    errors: List[str]
