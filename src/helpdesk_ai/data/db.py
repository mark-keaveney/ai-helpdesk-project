from __future__ import annotations
import sqlite3
from pathlib import Path

def connect(db_path: str) -> sqlite3.Connection:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON;")
    return con

def apply_schema(db_path: str, schema_path: Path) -> None:
    if not schema_path.exists():
        raise FileNotFoundError(schema_path)
    with connect(db_path) as con:
        con.executescript(schema_path.read_text(encoding="utf-8"))
