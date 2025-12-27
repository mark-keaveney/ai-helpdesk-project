from __future__ import annotations
from typing import Any, Dict, List, TypedDict

class GraphState(TypedDict, total=False):
    IssueId: int
    RawDescription: str
    CurrentStatus: str

    TicketId: str
    RunId: str

    Triage: Dict[str, Any]
    Route: Dict[str, Any]
    Resolution: Dict[str, Any]
    Validation: Dict[str, Any]
    Scoring: Dict[str, Any]

    audit: List[str]
    errors: List[str]
