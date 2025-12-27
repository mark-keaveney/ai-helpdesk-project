from __future__ import annotations
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    HelpDeskDbPath: str = os.getenv("HELPDESK_DB_PATH", "helpdesk.db")
    TestMetricsDbPath: str = os.getenv("TESTMETRICS_DB_PATH", "testmetrics.db")
    LogLevel: str = os.getenv("LOG_LEVEL", "INFO")
    ModelVersion: str = os.getenv("MODEL_VERSION", "v1.0")
    PolicyVersion: str = os.getenv("POLICY_VERSION", "POC-1.0")

settings = Settings()
