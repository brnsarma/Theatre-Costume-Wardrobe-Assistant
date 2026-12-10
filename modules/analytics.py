"""Analytics queries and Plotly figure builders for the wardrobe dashboard."""

import pandas as pd
import plotly.express as px

from modules.database import get_connection, table_exists


def get_kpi_summary() -> dict:
    """Return high-level production KPIs across the wardrobe database."""
    conn = get_connection()
    try:
        total_costumes, available_costumes, attention_costumes, total_value = conn.execute(
            """
            SELECT
                COUNT(*),
                SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status IN ('Missing', 'Repair') THEN 1 ELSE 0 END),
                COALESCE(SUM(estimated_value), 0)
            FROM costumes
            """
        ).fetchone()

        total_alt_cost = conn.execute(
            "SELECT COALESCE(SUM(cost), 0) FROM alterations"
        ).fetchone()[0]

        conflicts_count = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT 1
                FROM assignments
                WHERE assignment_status != 'Cancelled'
                GROUP BY costume_id, scene_id
                HAVING COUNT(*) > 1
            )
            """
        ).fetchone()[0]

        verified_reviews = 0
        total_reviews = 0
        if table_exists(conn, "continuity_reviews"):
            total_reviews, verified_reviews = conn.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(CASE WHEN review_status = 'Verified' THEN 1 ELSE 0 END)
                FROM continuity_reviews
                """
            ).fetchone()

        return {
            "total_costumes": total_costumes or 0,
            "available_costumes": available_costumes or 0,
            "attention_costumes": attention_costumes or 0,
            "total_value": float(total_value or 0.0),
            "total_alteration_cost": float(total_alt_cost or 0.0),
            "active_conflicts": conflicts_count or 0,
            "verified_reviews": verified_reviews or 0,
            "total_reviews": total_reviews or 0,
        }
    finally:
        conn.close()


def costume_status_chart():
    """Return a donut chart of costume counts by inventory status."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            "SELECT status, COUNT(*) AS count FROM costumes GROUP BY status",
            conn,
        )
    finally:
        conn.close()
    return px.pie(df, names="status", values="count", title="Costume Status Distribution", hole=0.4)


def costume_condition_chart():
    """Return a bar chart of costume counts by condition grade."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            """
            SELECT condition_grade, COUNT(*) AS count
            FROM costumes
            GROUP BY condition_grade
            ORDER BY count DESC
            """,
            conn,
        )
    finally:
        conn.close()
    return px.bar(
        df,
        x="condition_grade",
        y="count",
        color="condition_grade",
        title="Costume Condition Breakdown",
    )


def assignment_by_scene_chart():
    """Return a bar chart of active assignments ordered by scene sequence."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            """
            SELECT s.scene_name, s.scene_order, COUNT(a.assignment_id) AS total_assignments
            FROM assignments AS a
            JOIN scenes AS s ON a.scene_id = s.scene_id
            WHERE a.assignment_status != 'Cancelled'
            GROUP BY s.scene_id, s.scene_name, s.scene_order
            ORDER BY s.scene_order
            """,
            conn,
        )
    finally:
        conn.close()
    return px.bar(
        df,
        x="scene_name",
        y="total_assignments",
        title="Assignments per Scene",
        color="scene_name",
    )


def costume_categories_chart():
    """Return a treemap of costume categories."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            "SELECT category, COUNT(*) AS count FROM costumes GROUP BY category",
            conn,
        )
    finally:
        conn.close()
    return px.treemap(df, path=["category"], values="count", title="Costume Categories")


def alteration_trend_chart():
    """Return a line chart of alterations over time."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            """
            SELECT alteration_date, COUNT(*) AS total_alterations
            FROM alterations
            GROUP BY alteration_date
            ORDER BY alteration_date
            """,
            conn,
        )
    finally:
        conn.close()
    return px.line(
        df,
        x="alteration_date",
        y="total_alterations",
        title="Alteration Trends Over Time",
        markers=True,
    )


def alteration_cost_by_type_chart():
    """Return a bar chart summarizing alteration spend by alteration type."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            """
            SELECT alteration_type, ROUND(SUM(cost), 2) AS total_cost
            FROM alterations
            GROUP BY alteration_type
            ORDER BY total_cost DESC
            """,
            conn,
        )
    finally:
        conn.close()
    return px.bar(
        df,
        x="alteration_type",
        y="total_cost",
        color="alteration_type",
        title="Alteration Cost by Type ($)",
    )


def performer_workload_chart():
    """Return a bar chart of active assignments per performer."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(
            """
            SELECT p.performer_name, COUNT(a.assignment_id) AS assignment_count
            FROM assignments AS a
            JOIN performers AS p ON a.performer_id = p.performer_id
            WHERE a.assignment_status != 'Cancelled'
            GROUP BY p.performer_name
            ORDER BY assignment_count DESC
            """,
            conn,
        )
    finally:
        conn.close()
    return px.bar(
        df,
        x="performer_name",
        y="assignment_count",
        title="Performer Workload (Assignments)",
        color="performer_name",
    )
