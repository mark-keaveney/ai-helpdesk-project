from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import uuid
from typing import Any, Dict, Optional
from .db import connect, apply_schema

ISO = "%Y-%m-%dT%H:%M:%SZ"
def now_iso() -> str:
    return datetime.now(timezone.utc).strftime(ISO)

def new_run_id() -> str:
    return uuid.uuid4().hex

@dataclass
class TestMetricsRepo:
    db_path: str

    def init(self) -> None:
        apply_schema(self.db_path, Path(__file__).with_name("testmetrics_schema.sql"))

    def create_experiment_run(self, run_name: str, model_version: str, policy_version: str, notes: str = "") -> str:
        run_id = new_run_id()
        with connect(self.db_path) as con:
            con.execute(
                '''
                INSERT INTO ExperimentRun (RunId, RunName, RunAt, ModelVersion, PolicyVersion, Notes)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (run_id, run_name, now_iso(), model_version, policy_version, notes),
            )
        return run_id

    def ensure_run(self, state_run_id: Optional[str], run_name: str, model_version: str, policy_version: str) -> str:
        if state_run_id:
            return state_run_id
        return self.create_experiment_run(run_name, model_version, policy_version, notes="Auto-created by graph.")

    def upsert_ticket(self, t: Dict[str, Any]) -> None:
        with connect(self.db_path) as con:
            con.execute(
                '''
                INSERT INTO Ticket
                (TicketId, DataWindowDate, SourceChannel, CreatedAt, Category, Priority,
                 ResolverGroupId, AssignedAnalystId, SlaTargetMinutes, SlaBreached, IsAnonymised)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(TicketId) DO UPDATE SET
                  DataWindowDate=excluded.DataWindowDate,
                  SourceChannel=excluded.SourceChannel,
                  CreatedAt=excluded.CreatedAt,
                  Category=excluded.Category,
                  Priority=excluded.Priority,
                  ResolverGroupId=excluded.ResolverGroupId,
                  AssignedAnalystId=excluded.AssignedAnalystId,
                  SlaTargetMinutes=excluded.SlaTargetMinutes,
                  SlaBreached=excluded.SlaBreached,
                  IsAnonymised=excluded.IsAnonymised
                ''',
                (
                    t["TicketId"],
                    t.get("DataWindowDate"),
                    t.get("SourceChannel"),
                    t.get("CreatedAt"),
                    t.get("Category"),
                    t.get("Priority"),
                    t.get("ResolverGroupId"),
                    t.get("AssignedAnalystId"),
                    t.get("SlaTargetMinutes"),
                    None if t.get("SlaBreached") is None else (1 if t.get("SlaBreached") else 0),
                    None if t.get("IsAnonymised") is None else (1 if t.get("IsAnonymised") else 0),
                ),
            )

    def upsert_proposed_outcome(self, run_id: str, ticket_id: str, row: Dict[str, Any]) -> None:
        with connect(self.db_path) as con:
            con.execute(
                '''
                INSERT INTO ProposedOutcome
                (RunId, TicketId, PredictedCategory, PredictedPriority, PredictedResolverGroupId,
                 PredictedAssigneeId, ConfidenceScore, RecommendedActionsJson, ExplanationTraceJson)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(RunId, TicketId) DO UPDATE SET
                  PredictedCategory=excluded.PredictedCategory,
                  PredictedPriority=excluded.PredictedPriority,
                  PredictedResolverGroupId=excluded.PredictedResolverGroupId,
                  PredictedAssigneeId=excluded.PredictedAssigneeId,
                  ConfidenceScore=excluded.ConfidenceScore,
                  RecommendedActionsJson=excluded.RecommendedActionsJson,
                  ExplanationTraceJson=excluded.ExplanationTraceJson
                ''',
                (
                    run_id, ticket_id,
                    row.get("PredictedCategory"),
                    row.get("PredictedPriority"),
                    row.get("PredictedResolverGroupId"),
                    row.get("PredictedAssigneeId"),
                    row.get("ConfidenceScore"),
                    row.get("RecommendedActionsJson"),
                    row.get("ExplanationTraceJson"),
                ),
            )

    def upsert_proposed_metrics(self, run_id: str, ticket_id: str, row: Dict[str, Any]) -> None:
        with connect(self.db_path) as con:
            con.execute(
                '''
                INSERT INTO ProposedMetrics
                (RunId, TicketId, TriageCompletedAt, ExpectedTtfrSeconds, ExpectedTtrSeconds,
                 ExpectedQueueWaitSeconds, ExpectedReassignmentCount, SlaRiskScore, ProfileId)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(RunId, TicketId) DO UPDATE SET
                  TriageCompletedAt=excluded.TriageCompletedAt,
                  ExpectedTtfrSeconds=excluded.ExpectedTtfrSeconds,
                  ExpectedTtrSeconds=excluded.ExpectedTtrSeconds,
                  ExpectedQueueWaitSeconds=excluded.ExpectedQueueWaitSeconds,
                  ExpectedReassignmentCount=excluded.ExpectedReassignmentCount,
                  SlaRiskScore=excluded.SlaRiskScore,
                  ProfileId=excluded.ProfileId
                ''',
                (
                    run_id, ticket_id,
                    row.get("TriageCompletedAt"),
                    row.get("ExpectedTtfrSeconds"),
                    row.get("ExpectedTtrSeconds"),
                    row.get("ExpectedQueueWaitSeconds"),
                    row.get("ExpectedReassignmentCount"),
                    row.get("SlaRiskScore"),
                    row.get("ProfileId"),
                ),
            )
