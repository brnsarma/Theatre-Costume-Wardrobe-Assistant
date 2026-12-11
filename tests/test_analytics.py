import logging
import sqlite3

import pandas as pd
import plotly.graph_objects as go
import pytest

from modules import analytics


CHART_FUNCTIONS = [
    analytics.costume_status_chart,
    analytics.assignment_by_scene_chart,
    analytics.costume_categories_chart,
    analytics.alteration_trend_chart,
    analytics.alteration_types_chart,
    analytics.tailor_workload_chart,
    analytics.performer_workload_chart,
]


# ------------------------------------------------------
# Smoke tests against the real project database
# ------------------------------------------------------

@pytest.mark.parametrize("chart", CHART_FUNCTIONS)
def test_charts_build_on_real_database(chart):

    assert isinstance(chart(), go.Figure)


def test_kpis_on_real_database():

    kpis = analytics.get_kpi_summary()

    assert kpis["total_costumes"] > 0
    assert 0 <= kpis["availability_rate"] <= 100


# ------------------------------------------------------
# Data layer (known fixture data)
# ------------------------------------------------------

def test_costume_status_df(test_db):

    df = analytics.costume_status_df()

    assert dict(zip(df["status"], df["count"])) == {
        "Available": 2,
        "Missing": 1,
        "Repair": 1,
    }


def test_costume_status_df_groups_null_status_as_unknown(tmp_path, monkeypatch):
    # The current schema forbids NULL status, but databases created before that
    # constraint may still contain it, so the query must cope with legacy data.
    legacy = tmp_path / "legacy.db"
    conn = sqlite3.connect(legacy)
    conn.execute(
        "CREATE TABLE costumes (costume_id INTEGER PRIMARY KEY, costume_name TEXT, status TEXT)"
    )
    conn.executemany(
        "INSERT INTO costumes VALUES (?, ?, ?)",
        [(1, "Royal Coat", "Available"), (2, "Plain Vest", None)],
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr("modules.database.DB_PATH", str(legacy))

    df = analytics.costume_status_df()

    assert "Unknown" in df["status"].tolist()


def test_assignments_by_scene_includes_scenes_with_zero_assignments(test_db):

    df = analytics.assignments_by_scene_df()

    counts = dict(zip(df["scene_name"], df["total_assignments"]))
    assert counts == {"Opening": 2, "Ballroom": 1, "Finale": 0}


def test_performer_workload_includes_idle_performers(test_db):

    df = analytics.performer_workload_df()

    counts = dict(zip(df["performer_name"], df["assignment_count"]))
    assert counts == {"Emma": 2, "Liam": 1, "Noah": 0}
    # Sorted busiest first
    assert df.iloc[0]["performer_name"] == "Emma"


def test_costume_categories_df(test_db):

    df = analytics.costume_categories_df()

    assert len(df) == 4
    assert df["count"].sum() == 4


def test_alteration_trend_df_has_real_dates_in_order(test_db):

    df = analytics.alteration_trend_df()

    assert pd.api.types.is_datetime64_any_dtype(df["alteration_date"])
    assert df["alteration_date"].is_monotonic_increasing
    # 2026-04-15 has two alterations
    busiest = df.loc[df["total_alterations"].idxmax()]
    assert busiest["total_alterations"] == 2
    assert busiest["alteration_date"] == pd.Timestamp("2026-04-15")


def test_alteration_trend_df_drops_unparseable_dates(test_db):

    conn = sqlite3.connect(test_db)
    conn.execute("UPDATE alterations SET alteration_date = 'not-a-date' WHERE alteration_id = 1")
    conn.commit()
    conn.close()

    df = analytics.alteration_trend_df()

    assert df["total_alterations"].sum() == 3


def test_alteration_types_and_tailor_dfs(test_db):

    types = analytics.alteration_types_df()
    tailors = analytics.tailor_workload_df()

    assert types.iloc[0]["alteration_type"] == "Hem Repair"
    assert types.iloc[0]["total"] == 2
    assert tailors.iloc[0]["tailor_name"] == "Mary"
    assert tailors.iloc[0]["total"] == 3


def test_kpi_summary_values(test_db):

    assert analytics.get_kpi_summary() == {
        "total_costumes": 4,
        "available_costumes": 2,
        "missing_costumes": 1,
        "in_repair_costumes": 1,
        "availability_rate": 50.0,
        "total_assignments": 3,
        "total_alterations": 4,
        "total_value": 375.0,
        "active_conflicts": 0,
        "attention_costumes": 2,
    }


# ------------------------------------------------------
# Charts with known data
# ------------------------------------------------------

def test_status_chart_is_a_titled_donut(test_db):

    fig = analytics.costume_status_chart()

    assert fig.layout.title.text == "Costume Status Distribution"
    assert fig.data[0].type == "pie"
    assert fig.data[0].hole == 0.4


def test_scene_chart_has_one_bar_per_scene(test_db):

    fig = analytics.assignment_by_scene_chart()

    assert sum(len(trace.x) for trace in fig.data) == 3


def test_categories_chart_is_a_treemap_with_one_tile_per_category(test_db):

    fig = analytics.costume_categories_chart()

    assert fig.data[0].type == "treemap"
    assert len(fig.data[0].labels) == 4


# ------------------------------------------------------
# Empty database: nothing should crash
# ------------------------------------------------------

@pytest.mark.parametrize("chart", CHART_FUNCTIONS)
def test_charts_show_placeholder_when_no_data(empty_db, chart):

    fig = chart()

    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 0
    assert fig.layout.annotations[0].text == "No data available"


def test_kpis_on_empty_database_do_not_divide_by_zero(empty_db):

    kpis = analytics.get_kpi_summary()

    assert kpis["total_costumes"] == 0
    assert kpis["availability_rate"] == 0.0
    assert kpis["total_value"] == 0


def test_empty_chart_logs_warning(empty_db, caplog):

    with caplog.at_level(logging.WARNING, logger="wardrobe"):
        analytics.costume_status_chart()

    assert "No data for chart: Costume Status Distribution" in caplog.text


# ------------------------------------------------------
# Error handling
# ------------------------------------------------------

def test_query_errors_are_logged_and_raised_as_sqlite_errors(tmp_path, monkeypatch, caplog):

    broken = tmp_path / "broken.db"
    sqlite3.connect(broken).close()  # valid file, but no tables
    monkeypatch.setattr("modules.database.DB_PATH", str(broken))

    with caplog.at_level(logging.ERROR, logger="wardrobe"):
        with pytest.raises(sqlite3.Error):
            analytics.costume_status_chart()

    assert "Analytics query failed: costume_status" in caplog.text
