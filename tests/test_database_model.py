from pathlib import Path
import sqlite3

import pytest

from database.create_database import create_schema
from modules import alteration, assignment, conflict, continuity, database, inventory
from modules.dialogue_manager import process_query
from modules.memory import ConversationMemory

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "database" / "schema.sql"


@pytest.fixture
def enhanced_db(tmp_path, monkeypatch):
    db_path = tmp_path / "enhanced-test.db"
    create_schema(db_path=db_path, schema_path=SCHEMA_PATH)

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(
        """
        INSERT INTO productions (production_id, title, season, director, status)
        VALUES (1, 'Test Production', 'Fall 2026', 'Director A', 'Active');

        INSERT INTO roles (role_id, production_id, role_name, role_type)
        VALUES
            (1, 1, 'Queen Eleanor', 'Principal'),
            (2, 1, 'Royal Guard', 'Supporting');

        INSERT INTO performers (performer_id, performer_name, role_id, role_name, size, experience_level, contact_email)
        VALUES
            (1, 'Emma Johnson', 1, 'Queen Eleanor', 'M', 'Advanced', 'emma@test.org'),
            (2, 'James Moore', 2, 'Royal Guard', 'L', 'Intermediate', 'james@test.org');

        INSERT INTO costumes (costume_id, asset_tag, costume_name, category, size, color, condition_grade, status, storage_location, estimated_value)
        VALUES
            (1, 'COS-0001', 'Royal Velvet Gown', 'Gown', 'M', 'Red', 'Good', 'Available', 'Wardrobe Room 1', 1200),
            (2, 'COS-0002', 'Guard Tunic', 'Uniform', 'S', 'Blue', 'Damaged', 'Repair', 'Wardrobe Room 2', 300);

        INSERT INTO scenes (scene_id, production_id, act_number, scene_order, scene_name, duration_minutes, quick_change_required)
        VALUES
            (1, 1, 1, 1, 'Act I - Royal Court', 12, 'No'),
            (2, 1, 1, 2, 'Act I - Gate', 10, 'Yes');

        INSERT INTO assignments (assignment_id, performer_id, costume_id, scene_id, role_id, assignment_status, assignment_date)
        VALUES
            (1, 1, 1, 1, 1, 'Fitted', '2026-01-01'),
            (2, 2, 1, 1, 2, 'Assigned', '2026-01-01'),
            (3, 2, 2, 2, 2, 'Assigned', '2026-01-01'),
            (4, 1, 2, 2, 1, 'Cancelled', '2026-01-01');
        """
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_PATH", str(db_path))
    return db_path


def test_foreign_key_and_check_constraints_enforced(enhanced_db):
    conn = database.get_connection()
    try:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO assignments (performer_id, costume_id, scene_id, assignment_date)
                VALUES (999, 1, 1, '2026-01-01')
                """
            )
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO costumes (asset_tag, costume_name, category, status, storage_location, estimated_value)
                VALUES ('COS-9999', 'Bad Status Item', 'Cape', 'InvalidStatus', 'Room 1', 100)
                """
            )
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO assignments (performer_id, costume_id, scene_id, assignment_date)
                VALUES (1, 1, 1, '2026-01-01')
                """
            )
    finally:
        conn.close()


def test_inventory_status_update_records_audit_log(enhanced_db):
    prev_status, name = inventory.update_costume_status(
        costume_id=2,
        new_status="Available",
        performed_by="Tester",
        notes="Repaired seam",
    )
    assert prev_status == "Repair"
    assert name == "Guard Tunic"

    items = inventory.get_inventory_items(status="Available")
    assert {item["costume_name"] for item in items} == {"Royal Velvet Gown", "Guard Tunic"}

    logs = inventory.get_inventory_logs(costume_id=2)
    assert len(logs) == 1
    assert logs[0]["action_type"] == "Repair Completed"
    assert logs[0]["previous_status"] == "Repair"
    assert logs[0]["new_status"] == "Available"


def test_continuity_review_upsert_and_timeline(enhanced_db):
    continuity.upsert_continuity_review(
        performer_id=1,
        scene_id=1,
        expected_costume_id=1,
        review_status="Verified",
        reviewed_by="Lead",
        review_date="2026-04-20",
        notes="Looks great",
    )
    continuity.upsert_continuity_review(
        performer_id=1,
        scene_id=1,
        expected_costume_id=1,
        review_status="Flagged",
        reviewed_by="Lead",
        review_date="2026-04-21",
        notes="Hem needs adjustment",
    )

    timeline = continuity.get_continuity_timeline_details(1)
    assert len(timeline) == 1
    assert timeline[0]["review_status"] == "Flagged"
    assert timeline[0]["review_notes"] == "Hem needs adjustment"


def test_conflicts_and_size_mismatches_ignore_cancelled(enhanced_db):
    conflicts = conflict.detect_detailed_conflicts()
    assert len(conflicts) == 1
    assert conflicts[0]["costume_name"] == "Royal Velvet Gown"
    assert conflicts[0]["conflict_count"] == 2
    assert "Emma Johnson" in conflicts[0]["performers"]
    assert "James Moore" in conflicts[0]["performers"]

    mismatches = assignment.get_assignment_size_mismatches()
    assert len(mismatches) == 2
    assert all(m["performer_name"] == "James Moore" for m in mismatches)
    assert {m["costume_name"] for m in mismatches} == {"Royal Velvet Gown", "Guard Tunic"}


def test_alteration_add_and_dialogue_routing(enhanced_db):
    alt_id = alteration.add_alteration(
        costume_id=2,
        performer_id=2,
        tailor_name="Sarah Mitchell",
        alteration_type="Size Adjustment",
        alteration_date="2026-04-25",
        status="Completed",
        cost=55.0,
        remarks="Let out waist",
    )
    assert alt_id > 0

    mem = ConversationMemory()
    assert "Guard Tunic" in process_query("Which costumes need repair?", mem)
    assert "COS-0001" in process_query("Where is Royal Velvet Gown stored?", mem)
    assert "Royal Velvet Gown" in process_query("Show alterations for COS-0001", mem)
    assert "Royal Velvet Gown" in process_query("Check costume conflicts", mem)
    assert "Royal Velvet Gown" in process_query("Show assignments for Queen Eleanor", mem)
