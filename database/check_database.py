"""Inspect database tables, row counts, and foreign key integrity."""

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.database import get_connection


def main() -> None:
    conn = get_connection()
    try:
        tables = pd.read_sql_query(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """,
            conn,
        )
        counts = []
        for table_name in tables["name"]:
            row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            counts.append({"table": table_name, "rows": row_count})

        print(pd.DataFrame(counts).to_string(index=False))
        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        print(f"\nForeign key check issues: {len(fk_errors)}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
