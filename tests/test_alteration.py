import logging
import sqlite3
from datetime import date, timedelta

import pytest

from modules.alteration import (
    AlterationError,
    add_alteration,
    get_all_costume_names,
    get_alteration_history,
    get_alteration_summary,
    get_alterations,
    get_costumes_with_alterations,
    get_tailor_workload,
)


# ------------------------------------------------------
# Smoke test against the real project database
# ------------------------------------------------------

def test_alteration_history():

    result = get_alterations(
        "Royal Coat"
    )

    assert isinstance(
        result,
        list
    )


# ------------------------------------------------------
# get_alterations / get_alteration_history
# ------------------------------------------------------

def test_get_alterations_returns_rows_newest_first(test_db):

    rows = get_alterations("Royal Coat")

    assert len(rows) == 3
    # (date, tailor, type, remarks)
    assert rows[0][0] == "2026-04-15"
    assert rows[-1][0] == "2026-03-01"
    assert len(rows[0]) == 4


def test_get_alterations_same_day_uses_latest_record_first(test_db):

    rows = get_alterations("Royal Coat")

    # Two records share 2026-04-15; the one inserted last (#3) comes first
    assert rows[0][3] == "third"
    assert rows[1][3] == "second"


def test_get_alterations_is_case_and_space_insensitive(test_db):

    assert len(get_alterations("  royal coat  ")) == 3


@pytest.mark.parametrize("name", ["", "   ", None])
def test_get_alterations_blank_costume_returns_empty_list(test_db, name):

    assert get_alterations(name) == []


def test_get_alterations_unknown_costume_returns_empty_list(test_db):

    assert get_alterations("Does Not Exist") == []


def test_get_alterations_costume_without_records(test_db):

    assert get_alterations("Plain Vest") == []


def test_get_alterations_is_safe_against_sql_injection(test_db):

    assert get_alterations("x' OR '1'='1") == []


def test_get_alteration_history_returns_dicts(test_db):

    history = get_alteration_history("Blue Gown")

    assert history == [
        {
            "date": "2026-02-10",
            "tailor": "Mary",
            "type": "Color Touch-up",
            "remarks": "gown fix",
        }
    ]


def test_get_alterations_logs_result(test_db, caplog):

    with caplog.at_level(logging.INFO, logger="wardrobe"):
        get_alterations("Royal Coat")

    assert "Fetched 3 alteration(s) for 'Royal Coat'" in caplog.text


def test_get_alterations_blank_name_logs_warning(test_db, caplog):

    with caplog.at_level(logging.WARNING, logger="wardrobe"):
        get_alterations("")

    assert "without a costume name" in caplog.text


# ------------------------------------------------------
# Listing helpers
# ------------------------------------------------------

def test_costumes_with_alterations_are_distinct_and_sorted(test_db):

    assert get_costumes_with_alterations() == ["Blue Gown", "Royal Coat"]


def test_all_costume_names_includes_costumes_without_alterations(test_db):

    names = get_all_costume_names()

    assert "Plain Vest" in names
    assert len(names) == 4


def test_listing_on_empty_database(empty_db):

    assert get_costumes_with_alterations() == []
    assert get_all_costume_names() == []


# ------------------------------------------------------
# Summaries
# ------------------------------------------------------

def test_summary_for_whole_wardrobe(test_db):

    summary = get_alteration_summary()

    assert summary["total"] == 4
    assert summary["latest_date"] == "2026-04-15"
    assert summary["by_type"]["Hem Repair"] == 2
    assert summary["by_tailor"] == {"Mary": 3, "Sarah": 1}


def test_summary_for_single_costume(test_db):

    summary = get_alteration_summary("Blue Gown")

    assert summary["total"] == 1
    assert summary["by_tailor"] == {"Mary": 1}


def test_summary_for_costume_without_records(test_db):

    summary = get_alteration_summary("Plain Vest")

    assert summary == {
        "total": 0,
        "latest_date": None,
        "by_type": {},
        "by_tailor": {},
    }


def test_summary_on_empty_database(empty_db):

    assert get_alteration_summary()["total"] == 0


def test_tailor_workload_is_sorted_busiest_first(test_db):

    assert get_tailor_workload() == [("Mary", 3), ("Sarah", 1)]


# ------------------------------------------------------
# add_alteration
# ------------------------------------------------------

def test_add_alteration_saves_record(test_db):

    new_id = add_alteration(
        "Red Cape", "Anna", "Zipper Replacement", "new zip", "2026-05-01"
    )

    assert new_id > 4

    rows = get_alterations("Red Cape")
    assert rows == [("2026-05-01", "Anna", "Zipper Replacement", "new zip")]


def test_add_alteration_trims_input_and_ignores_costume_case(test_db):

    add_alteration("  red cape ", "  Anna ", " Hem Repair ", "  ", "2026-05-01")

    assert get_alterations("Red Cape") == [
        ("2026-05-01", "Anna", "Hem Repair", "")
    ]


def test_add_alteration_defaults_to_today(test_db):

    add_alteration("Red Cape", "Anna", "Hem Repair")

    assert get_alterations("Red Cape")[0][0] == date.today().strftime("%Y-%m-%d")


def test_add_alteration_accepts_date_object(test_db):

    add_alteration("Red Cape", "Anna", "Hem Repair", alteration_date=date(2026, 1, 5))

    assert get_alterations("Red Cape")[0][0] == "2026-01-05"


@pytest.mark.parametrize(
    "costume, tailor, alt_type, message",
    [
        ("", "Anna", "Hem Repair", "Costume name is required"),
        ("Red Cape", "", "Hem Repair", "Tailor name is required"),
        ("Red Cape", "Anna", "", "Alteration type is required"),
        ("Red Cape", "   ", "Hem Repair", "Tailor name is required"),
        (None, "Anna", "Hem Repair", "Costume name is required"),
    ],
)
def test_add_alteration_requires_mandatory_fields(
    test_db, costume, tailor, alt_type, message
):

    with pytest.raises(AlterationError, match=message):
        add_alteration(costume, tailor, alt_type, "", "2026-05-01")


def test_add_alteration_unknown_costume(test_db):

    with pytest.raises(AlterationError, match="was not found"):
        add_alteration("Ghost Costume", "Anna", "Hem Repair", "", "2026-05-01")


@pytest.mark.parametrize("bad_date", ["01/05/2026", "2026-13-40", "yesterday"])
def test_add_alteration_rejects_invalid_date(test_db, bad_date):

    with pytest.raises(AlterationError, match="Invalid date"):
        add_alteration("Red Cape", "Anna", "Hem Repair", "", bad_date)


def test_add_alteration_rejects_future_date(test_db):

    tomorrow = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")

    with pytest.raises(AlterationError, match="future"):
        add_alteration("Red Cape", "Anna", "Hem Repair", "", tomorrow)


def test_add_alteration_rejects_overlong_text(test_db):

    with pytest.raises(AlterationError, match="at most"):
        add_alteration("Red Cape", "A" * 201, "Hem Repair", "", "2026-05-01")

    with pytest.raises(AlterationError, match="at most"):
        add_alteration("Red Cape", "Anna", "Hem Repair", "x" * 501, "2026-05-01")


def test_failed_add_does_not_change_database(test_db):

    before = get_alteration_summary()["total"]

    with pytest.raises(AlterationError):
        add_alteration("Ghost Costume", "Anna", "Hem Repair", "", "2026-05-01")

    assert get_alteration_summary()["total"] == before


def test_add_alteration_is_safe_against_sql_injection(test_db):

    add_alteration(
        "Red Cape", "Robert'); DROP TABLE alterations;--", "Hem Repair", "", "2026-05-01"
    )

    # Table still exists and the odd name was stored as plain text
    assert get_alteration_summary()["total"] == 5


def test_add_alteration_logs_success_and_rejection(test_db, caplog):

    with caplog.at_level(logging.INFO, logger="wardrobe"):
        add_alteration("Red Cape", "Anna", "Hem Repair", "", "2026-05-01")
        with pytest.raises(AlterationError):
            add_alteration("Ghost Costume", "Anna", "Hem Repair", "", "2026-05-01")

    assert "Added alteration #" in caplog.text
    assert "Rejected alteration for 'Ghost Costume'" in caplog.text


def test_database_errors_are_logged_and_raised(tmp_path, monkeypatch, caplog):

    # A valid SQLite file that has no tables at all
    broken = tmp_path / "broken.db"
    sqlite3.connect(broken).close()
    monkeypatch.setattr("modules.database.DB_PATH", str(broken))

    with caplog.at_level(logging.ERROR, logger="wardrobe"):
        with pytest.raises(sqlite3.Error):
            get_alterations("Royal Coat")

    assert "Failed to fetch alterations" in caplog.text
