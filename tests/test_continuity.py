import sqlite3

import pytest

import modules.continuity as continuity
from modules.dialogue_manager import process_query
from modules.memory import ConversationMemory


@pytest.fixture
def continuity_db(tmp_path, monkeypatch):
    db_path = tmp_path / "continuity-test.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE performers (
            performer_id INTEGER PRIMARY KEY,
            performer_name TEXT NOT NULL,
            role_name TEXT NOT NULL
        );
        CREATE TABLE costumes (
            costume_id INTEGER PRIMARY KEY,
            costume_name TEXT NOT NULL,
            status TEXT
        );
        CREATE TABLE scenes (
            scene_id INTEGER PRIMARY KEY,
            scene_name TEXT NOT NULL
        );
        CREATE TABLE assignments (
            assignment_id INTEGER PRIMARY KEY,
            performer_id INTEGER,
            costume_id INTEGER,
            scene_id INTEGER
        );
        INSERT INTO performers VALUES (1, 'Emma Johnson', 'Queen Eleanor');
        INSERT INTO performers VALUES (2, 'Emma Stone', 'Village Elder');
        INSERT INTO performers VALUES (3, 'David Miller', 'King Richard');
        INSERT INTO costumes VALUES (1, 'Royal Velvet Gown', 'Available');
        INSERT INTO costumes VALUES (2, 'Battle Armor', 'Repair');
        INSERT INTO scenes VALUES (1, 'Act I - Royal Court');
        INSERT INTO scenes VALUES (2, 'Act II - Battlefield');
        INSERT INTO assignments VALUES (1, 1, 1, 1);
        INSERT INTO assignments VALUES (2, 1, 2, 2);
        """
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(
        continuity,
        "get_connection",
        lambda: sqlite3.connect(db_path),
    )
    return db_path


def test_resolves_full_name_case_insensitively(continuity_db):
    result = continuity.resolve_performer("CHECK continuity for EMMA JOHNSON")
    assert result["status"] == "found"
    assert result["performer"]["performer_name"] == "Emma Johnson"


def test_resolves_unique_partial_name_and_role_name(continuity_db):
    partial = continuity.resolve_performer("check continuity for Johnson")
    role = continuity.resolve_performer("check continuity for Queen Eleanor")
    assert partial["status"] == "found"
    assert partial["performer"]["performer_name"] == "Emma Johnson"
    assert role["status"] == "found"
    assert role["performer"]["performer_name"] == "Emma Johnson"


def test_ambiguous_partial_name_requires_clarification(continuity_db):
    result = continuity.resolve_performer("check continuity for Emma")
    assert result["status"] == "ambiguous"
    assert {item["performer_name"] for item in result["candidates"]} == {
        "Emma Johnson", "Emma Stone"
    }


def test_unknown_and_missing_names_are_distinguished(continuity_db):
    assert continuity.resolve_performer("check continuity")["status"] == "missing"
    assert continuity.resolve_performer("check continuity for Unknown Person")["status"] == "not_found"


def test_continuity_includes_costume_inventory_status(continuity_db):
    performer = continuity.resolve_performer("Emma Johnson")["performer"]
    rows = continuity.get_continuity_by_performer(performer["performer_id"])
    assert rows == [
        ("Act I - Royal Court", "Royal Velvet Gown", "Available"),
        ("Act II - Battlefield", "Battle Armor", "Repair"),
    ]


def test_chat_asks_for_name_and_reports_ambiguous_match(continuity_db):
    memory = ConversationMemory()
    missing = process_query("check continuity", memory)
    ambiguous = process_query("check continuity for Emma", memory)
    assert "Which performer or character" in missing
    assert "more than one match" in ambiguous


def test_chat_uses_role_name_and_warns_about_unavailable_costume(continuity_db):
    response = process_query("check continuity for Queen Eleanor", ConversationMemory())
    assert "Emma Johnson" in response
    assert "Battle Armor — Repair" in response
    assert "not marked Available" in response
