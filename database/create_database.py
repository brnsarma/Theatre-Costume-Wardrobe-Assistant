"""Create the SQLite database schema from database/schema.sql."""

from pathlib import Path
import sqlite3

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "database" / "wardrobe.db"
SCHEMA_PATH = ROOT_DIR / "database" / "schema.sql"


def create_schema(
    db_path: Path = DB_PATH,
    schema_path: Path = SCHEMA_PATH,
) -> None:
    """Execute schema.sql against the target SQLite database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = schema_path.read_text(encoding="utf-8")
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    create_schema()
    print("Schema created successfully")
