from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from .db import connect, apply_schema

ISO = "%Y-%m-%dT%H:%M:%SZ"
def now_iso() -> str:
    return datetime.now(timezone.utc).strftime(ISO)

@dataclass
class HelpDeskRepo:
    db_path: str

    def init(self) -> None:
        apply_schema(self.db_path, Path(__file__).with_name("helpdesk_schema.sql"))

    def create_issue(self, description: str, status: str = "New") -> int:
        with connect(self.db_path) as con:
            cur = con.execute(
                "INSERT INTO Issue (Description, CurrentStatus, CreatedAt) VALUES (?, ?, ?)",
                (description, status, now_iso()),
            )
            return int(cur.lastrowid)

    def set_issue_status(self, issue_id: int, status: str, closed: bool = False) -> None:
        with connect(self.db_path) as con:
            if closed:
                con.execute(
                    "UPDATE Issue SET CurrentStatus=?, ClosedAt=? WHERE IssueId=?",
                    (status, now_iso(), issue_id),
                )
            else:
                con.execute("UPDATE Issue SET CurrentStatus=? WHERE IssueId=?", (status, issue_id))

    def log_ai_decision(
        self,
        issue_id: int,
        decision_type: str,
        suggested_value: str,
        confidence: float,
        model_version: str,
        is_accepted: bool,
    ) -> int:
        with connect(self.db_path) as con:
            cur = con.execute(
                '''
                INSERT INTO AiDecisionLog
                (IssueId, DecisionType, SuggestedValue, ConfidenceScore, ModelVersion, IsAccepted, CreatedAt)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''',
                (issue_id, decision_type, suggested_value, confidence, model_version, 1 if is_accepted else 0, now_iso()),
            )
            return int(cur.lastrowid)

    def create_assignment(
        self,
        issue_id: int,
        analyst_id: int,
        assigned_by_ai: bool,
        reason: Optional[str],
        status: str = "Active",
    ) -> int:
        with connect(self.db_path) as con:
            cur = con.execute(
                '''
                INSERT INTO IssueAssignment
                (IssueId, AnalystId, AssignedByAi, AssignmentReason, Status, AssignedAt)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (issue_id, analyst_id, 1 if assigned_by_ai else 0, reason, status, now_iso()),
            )
            return int(cur.lastrowid)

    def get_active_analyst_for_demo(self) -> int:
        with connect(self.db_path) as con:
            row = con.execute(
                "SELECT AnalystId FROM Analyst WHERE IsActive=1 ORDER BY AnalystId LIMIT 1"
            ).fetchone()
            if row:
                return int(row["AnalystId"])

            cur = con.execute(
                "INSERT INTO Analyst (Name, Email, IsActive) VALUES (?, ?, ?)",
                ("Default Analyst", "default.analyst@example.com", 1),
            )
            analyst_id = int(cur.lastrowid)

            con.execute(
                "INSERT OR IGNORE INTO AnalystProfile (AnalystId, TotalXpScore, CurrentLevel, BadgesEarned) VALUES (?, ?, ?, ?)",
                (analyst_id, 0, "Novice", "[]"),
            )
            return analyst_id

    def award_points(self, analyst_id: int, event_type: str, points: int, related_entity_id: Optional[int]) -> int:
        with connect(self.db_path) as con:
            cur = con.execute(
                '''
                INSERT INTO GamificationLedger
                (AnalystId, EventType, PointsAwarded, RelatedEntityId, Timestamp)
                VALUES (?, ?, ?, ?, ?)
                ''',
                (analyst_id, event_type, points, related_entity_id, now_iso()),
            )
            return int(cur.lastrowid)

    def increment_profile_xp(self, analyst_id: int, delta: int) -> None:
        with connect(self.db_path) as con:
            con.execute(
                '''
                INSERT INTO AnalystProfile (AnalystId, TotalXpScore, CurrentLevel, BadgesEarned)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(AnalystId) DO UPDATE SET
                  TotalXpScore = TotalXpScore + excluded.TotalXpScore
                ''',
                (analyst_id, delta, "Novice", "[]"),
            )
