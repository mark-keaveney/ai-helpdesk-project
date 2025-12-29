from __future__ import annotations
from dataclasses import dataclass
import logging
import os


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables with sensible defaults."""

    HelpDeskDbPath: str = os.getenv("HELPDESK_DB_PATH", "helpdesk.db")
    TestMetricsDbPath: str = os.getenv("TESTMETRICS_DB_PATH", "testmetrics.db")
    LogLevel: str = os.getenv("LOG_LEVEL", "INFO")
    ModelVersion: str = os.getenv("MODEL_VERSION", "v1.0")
    PolicyVersion: str = os.getenv("POLICY_VERSION", "POC-1.0")


settings = Settings()


def configure_logging() -> None:
    """Configure logging for the application based on settings."""
    logging.basicConfig(
        level=getattr(logging, settings.LogLevel.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


# Configure logging on module import
configure_logging()
