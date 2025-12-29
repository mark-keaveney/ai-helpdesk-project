"""Unit tests for individual graph nodes.

Tests node functions in isolation to verify:
- Correct state transformations (input state -> output patch)
- Edge case handling
- Error handling and validation
"""

import pytest
from unittest.mock import patch, MagicMock

from helpdesk_ai.state import GraphState
from helpdesk_ai.graph.nodes.triage import triage_node
from helpdesk_ai.graph.nodes.route import route_node, route_decision
from helpdesk_ai.graph.nodes.resolve import resolve_node
from helpdesk_ai.graph.nodes.validate import validate_node, validation_decision
from helpdesk_ai.graph.nodes.score import score_node


class TestTriageNode:
    """Tests for triage_node function."""

    @patch("helpdesk_ai.graph.nodes.triage.helpdesk")
    @patch("helpdesk_ai.graph.nodes.triage.testmetrics")
    def test_categorizes_mfa_as_access(self, mock_testmetrics, mock_helpdesk):
        """MFA-related issues should be categorized as Access."""
        mock_helpdesk.create_issue.return_value = 1
        mock_helpdesk.log_ai_decision.return_value = 1

        state: GraphState = {
            "RawDescription": "MFA token expired, cannot login",
            "audit": [],
            "errors": [],
        }
        result = triage_node(state)

        assert result["Triage"]["Category"] == "Access"
        assert "IssueId" in result

    @patch("helpdesk_ai.graph.nodes.triage.helpdesk")
    @patch("helpdesk_ai.graph.nodes.triage.testmetrics")
    def test_categorizes_password_as_access(self, mock_testmetrics, mock_helpdesk):
        """Password-related issues should be categorized as Access."""
        mock_helpdesk.create_issue.return_value = 2
        mock_helpdesk.log_ai_decision.return_value = 2

        state: GraphState = {
            "RawDescription": "Need to reset my password",
            "audit": [],
            "errors": [],
        }
        result = triage_node(state)

        assert result["Triage"]["Category"] == "Access"

    @patch("helpdesk_ai.graph.nodes.triage.helpdesk")
    @patch("helpdesk_ai.graph.nodes.triage.testmetrics")
    def test_categorizes_outage_as_p1(self, mock_testmetrics, mock_helpdesk):
        """Outage issues should be prioritized as P1."""
        mock_helpdesk.create_issue.return_value = 3
        mock_helpdesk.log_ai_decision.return_value = 3

        state: GraphState = {
            "RawDescription": "System outage affecting all users",
            "audit": [],
            "errors": [],
        }
        result = triage_node(state)

        assert result["Triage"]["Priority"] == "P1"

    @patch("helpdesk_ai.graph.nodes.triage.helpdesk")
    @patch("helpdesk_ai.graph.nodes.triage.testmetrics")
    def test_categorizes_down_as_p1(self, mock_testmetrics, mock_helpdesk):
        """Issues with 'down' keyword should be prioritized as P1."""
        mock_helpdesk.create_issue.return_value = 4
        mock_helpdesk.log_ai_decision.return_value = 4

        state: GraphState = {
            "RawDescription": "VPN is down since this morning",
            "audit": [],
            "errors": [],
        }
        result = triage_node(state)

        assert result["Triage"]["Priority"] == "P1"

    @patch("helpdesk_ai.graph.nodes.triage.helpdesk")
    @patch("helpdesk_ai.graph.nodes.triage.testmetrics")
    def test_default_category_is_incident(self, mock_testmetrics, mock_helpdesk):
        """Non-access issues should default to Incident category."""
        mock_helpdesk.create_issue.return_value = 5
        mock_helpdesk.log_ai_decision.return_value = 5

        state: GraphState = {
            "RawDescription": "Application is running slowly",
            "audit": [],
            "errors": [],
        }
        result = triage_node(state)

        assert result["Triage"]["Category"] == "Incident"
        assert result["Triage"]["Priority"] == "P3"


class TestRouteDecision:
    """Tests for route_decision edge function."""

    def test_handoff_for_service_desk(self):
        """ServiceDesk resolver group should trigger handoff."""
        state: GraphState = {"Route": {"ResolverGroupId": "ServiceDesk"}}
        assert route_decision(state) == "handoff"

    def test_handoff_for_major_incident(self):
        """MajorIncident resolver group should trigger handoff."""
        state: GraphState = {"Route": {"ResolverGroupId": "MajorIncident"}}
        assert route_decision(state) == "handoff"

    def test_resolve_for_ai_resolver(self):
        """AIResolver should proceed to resolve."""
        state: GraphState = {"Route": {"ResolverGroupId": "AIResolver"}}
        assert route_decision(state) == "resolve"

    def test_resolve_for_unknown_group(self):
        """Unknown resolver groups should default to resolve."""
        state: GraphState = {"Route": {"ResolverGroupId": "UnknownTeam"}}
        assert route_decision(state) == "resolve"

    def test_resolve_when_route_missing(self):
        """Missing Route should default to resolve."""
        state: GraphState = {}
        assert route_decision(state) == "resolve"


class TestValidationDecision:
    """Tests for validation_decision edge function."""

    def test_score_when_validation_passed(self):
        """Passed validation should proceed to score."""
        state: GraphState = {"Validation": {"Passed": True}}
        assert validation_decision(state) == "score"

    def test_resolve_when_validation_failed(self):
        """Failed validation should retry resolve."""
        state: GraphState = {"Validation": {"Passed": False}}
        assert validation_decision(state) == "resolve"

    def test_resolve_when_validation_missing(self):
        """Missing Validation should default to resolve (retry)."""
        state: GraphState = {}
        assert validation_decision(state) == "resolve"


class TestScoreNode:
    """Tests for score_node function with error handling."""

    @patch("helpdesk_ai.graph.nodes.score.helpdesk")
    def test_scores_successfully(self, mock_helpdesk):
        """Successful scoring should award points and close issue."""
        state: GraphState = {
            "IssueId": 123,
            "Route": {"AnalystId": 456},
            "audit": [],
            "errors": [],
        }
        result = score_node(state)

        assert result["Scoring"]["PointsAwarded"]["456"] == 10
        mock_helpdesk.award_points.assert_called_once()
        mock_helpdesk.increment_profile_xp.assert_called_once()
        mock_helpdesk.set_issue_status.assert_called_with(123, "Resolved", closed=True)

    def test_error_when_issue_id_missing(self):
        """Missing IssueId should return error in state."""
        state: GraphState = {
            "Route": {"AnalystId": 456},
            "audit": [],
            "errors": [],
        }
        result = score_node(state)

        assert "score_node: Missing IssueId in state" in result["errors"]
        assert "Scoring" not in result

    def test_error_when_analyst_id_missing(self):
        """Missing AnalystId should return error in state."""
        state: GraphState = {
            "IssueId": 123,
            "Route": {},
            "audit": [],
            "errors": [],
        }
        result = score_node(state)

        assert "score_node: Missing AnalystId in Route" in result["errors"]
        assert "Scoring" not in result

    def test_error_when_analyst_id_invalid(self):
        """Invalid AnalystId should return error in state."""
        state: GraphState = {
            "IssueId": 123,
            "Route": {"AnalystId": "not-a-number"},
            "audit": [],
            "errors": [],
        }
        result = score_node(state)

        assert any("Invalid AnalystId" in e for e in result["errors"])
        assert "Scoring" not in result


class TestResolveNode:
    """Tests for resolve_node function."""

    @patch("helpdesk_ai.graph.nodes.resolve.helpdesk")
    def test_generates_resolution(self, mock_helpdesk):
        """Should generate resolution with response and steps."""
        state: GraphState = {
            "IssueId": 123,
            "audit": [],
            "errors": [],
        }
        result = resolve_node(state)

        assert "SuggestedResponse" in result["Resolution"]
        assert "Steps" in result["Resolution"]
        assert len(result["Resolution"]["Steps"]) > 0
        mock_helpdesk.set_issue_status.assert_called_with(123, "InProgress")


class TestValidateNode:
    """Tests for validate_node function."""

    @patch("helpdesk_ai.graph.nodes.validate.testmetrics")
    def test_passes_valid_response(self, mock_testmetrics):
        """Responses >= 40 chars should pass validation."""
        state: GraphState = {
            "Resolution": {
                "SuggestedResponse": "This is a sufficiently long response that should pass validation checks."
            },
            "audit": [],
            "errors": [],
        }
        result = validate_node(state)

        assert result["Validation"]["Passed"] is True
        assert result["Validation"]["Score"] == 1.0
        assert len(result["Validation"]["Issues"]) == 0

    @patch("helpdesk_ai.graph.nodes.validate.testmetrics")
    def test_fails_short_response(self, mock_testmetrics):
        """Responses < 40 chars should fail validation."""
        state: GraphState = {
            "Resolution": {"SuggestedResponse": "Too short"},
            "audit": [],
            "errors": [],
        }
        result = validate_node(state)

        assert result["Validation"]["Passed"] is False
        assert result["Validation"]["Score"] == 0.5
        assert "Draft response too short." in result["Validation"]["Issues"]

    @patch("helpdesk_ai.graph.nodes.validate.testmetrics")
    def test_fails_empty_response(self, mock_testmetrics):
        """Empty responses should fail validation."""
        state: GraphState = {
            "Resolution": {"SuggestedResponse": ""},
            "audit": [],
            "errors": [],
        }
        result = validate_node(state)

        assert result["Validation"]["Passed"] is False

