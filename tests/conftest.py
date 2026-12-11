import os
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT_DIR)
)

# Keep the test run from writing log files into the project folder
os.environ.setdefault("LOG_TO_FILE", "false")

SCHEMA_FILE = ROOT_DIR / "database" / "schema.sql"


def _build_test_database(path):
    """Create a small, predictable database from the real schema."""
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))

    # The schema requires a parent production for scenes (NOT NULL foreign key)
    conn.execute(
        "INSERT INTO productions (production_id, title) VALUES (1, 'Test Production')"
    )

    # asset_tag is NOT NULL UNIQUE in the schema
    conn.executemany(
        "INSERT INTO costumes (costume_id, asset_tag, costume_name, category, size,"
        " color, status, storage_location, estimated_value) VALUES (?,?,?,?,?,?,?,?,?)",
        [
            (1, "TST-0001", "Royal Coat", "Coat", "M", "Red", "Available", "Rack A", 100.0),
            (2, "TST-0002", "Blue Gown", "Gown", "S", "Blue", "Missing", "Rack B", 200.0),
            (3, "TST-0003", "Red Cape", "Cape", "L", "Red", "Repair", "Rack C", 50.0),
            (4, "TST-0004", "Plain Vest", "Vest", "M", "Grey", "Available", "Rack D", 25.0),
        ],
    )

    conn.executemany(
        "INSERT INTO performers (performer_id, performer_name, role_name)"
        " VALUES (?,?,?)",
        [(1, "Emma", "Queen"), (2, "Liam", "King"), (3, "Noah", "Guard")],
    )

    conn.executemany(
        "INSERT INTO scenes (scene_id, production_id, act_number, scene_order,"
        " scene_name, duration_minutes) VALUES (?,?,?,?,?,?)",
        [
            (1, 1, 1, 1, "Opening", 10),
            (2, 1, 1, 2, "Ballroom", 15),
            (3, 1, 2, 3, "Finale", 12),
        ],
    )

    conn.executemany(
        "INSERT INTO assignments (assignment_id, performer_id, costume_id,"
        " scene_id, assignment_date) VALUES (?,?,?,?,?)",
        [
            (1, 1, 1, 1, "2026-01-01"),
            (2, 1, 2, 2, "2026-01-02"),
            (3, 2, 3, 1, "2026-01-03"),
        ],
    )

    conn.executemany(
        "INSERT INTO alterations (alteration_id, costume_id, alteration_date,"
        " tailor_name, alteration_type, remarks) VALUES (?,?,?,?,?,?)",
        [
            (1, 1, "2026-03-01", "Mary", "Hem Repair", "first"),
            (2, 1, "2026-04-15", "Sarah", "Sleeve Adjustment", "second"),
            (3, 1, "2026-04-15", "Mary", "Hem Repair", "third"),
            (4, 2, "2026-02-10", "Mary", "Color Touch-up", "gown fix"),
        ],
    )

    conn.commit()
    conn.close()


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """
    Point the application at a throw-away database for one test.

    Tests that write data use this fixture so the real
    database/wardrobe.db is never modified.
    """
    db_file = tmp_path / "test_wardrobe.db"
    _build_test_database(db_file)

    monkeypatch.setattr("modules.database.DB_PATH", str(db_file))
    return db_file


@pytest.fixture
def empty_db(tmp_path, monkeypatch):
    """A database with the correct schema but no rows."""
    db_file = tmp_path / "empty_wardrobe.db"

    conn = sqlite3.connect(db_file)
    conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()

    monkeypatch.setattr("modules.database.DB_PATH", str(db_file))
    return db_file
