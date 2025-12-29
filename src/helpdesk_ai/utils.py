"""Shared utility functions for the helpdesk AI application."""

from __future__ import annotations
from datetime import datetime, timezone

ISO_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def now_iso() -> str:
    """Return current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).strftime(ISO_FORMAT)

