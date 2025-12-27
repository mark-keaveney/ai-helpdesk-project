"""Quick script to view SQLite database contents."""
import sqlite3
import sys

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False


def view_db(db_path: str):
    conn = sqlite3.connect(db_path)
    
    print(f"\n{'='*60}")
    print(f"  Database: {db_path}")
    print(f"{'='*60}\n")
    
    # List tables
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    print("Tables:", [t[0] for t in tables])
    print()
    
    if HAS_PANDAS:
        # Use pandas for nice table output
        for (table_name,) in tables:
            df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
            print(f"--- {table_name} ({len(df)} rows) ---")
            if not df.empty:
                print(df.to_string())
            print()
    else:
        # Fallback to dict output
        conn.row_factory = sqlite3.Row
        for (table_name,) in tables:
            rows = conn.execute(f"SELECT * FROM {table_name}").fetchall()
            print(f"--- {table_name} ({len(rows)} rows) ---")
            if rows:
                print("Columns:", rows[0].keys())
                for row in rows[:10]:
                    print(dict(row))
            print()
    
    conn.close()


def get_df(db_path: str, table: str) -> "pd.DataFrame":
    """Get a table as a pandas DataFrame."""
    if not HAS_PANDAS:
        raise ImportError("pandas is required for get_df()")
    conn = sqlite3.connect(db_path)
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    conn.close()
    return df


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else "helpdesk.db"
    view_db(db)
