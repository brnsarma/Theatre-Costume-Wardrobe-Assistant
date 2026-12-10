"""Load CSV datasets into SQLite while preserving schema constraints and indexes."""

from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "wardrobe.db"
DATASET_PATH = ROOT / "datasets"
SCHEMA_PATH = ROOT / "database" / "schema.sql"

# Parent-to-child insertion order respects foreign key constraints.
LOAD_ORDER = [
    "productions",
    "roles",
    "performers",
    "costumes",
    "scenes",
    "assignments",
    "alterations",
    "inventory_log",
    "continuity_reviews",
]


def init_database(
    db_path: Path = DB_PATH,
    dataset_path: Path = DATASET_PATH,
    schema_path: Path = SCHEMA_PATH,
) -> None:
    """Create schema if needed and load CSV datasets using INSERT/APPEND."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = schema_path.read_text(encoding="utf-8")

    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        # Re-applying schema guarantees primary keys, foreign keys, checks, and indexes exist.
        conn.executescript(schema)

        for table in LOAD_ORDER:
            csv_file = dataset_path / f"{table}.csv"
            if not csv_file.is_file():
                continue
            df = pd.read_csv(csv_file)
            df.to_sql(table, conn, if_exists="append", index=False)

        violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if violations:
            raise sqlite3.IntegrityError(f"Foreign key violations detected: {violations}")
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_database()
    print("Database initialized successfully with constraints and indexes.")
