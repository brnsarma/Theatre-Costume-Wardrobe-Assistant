"""
Analytics module.

Two layers:

1. Data functions  (*_df, get_kpi_summary) - run the SQL and return pandas
   DataFrames / dictionaries. Easy to unit test, no plotting involved.
2. Chart functions (*_chart)               - turn the data into Plotly figures.
   When there is nothing to plot, a friendly "No data available" figure is
   returned instead of raising, so the dashboard never crashes.
"""

import sqlite3
import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.database import db_connection
from modules.logger import get_logger

logger = get_logger(__name__)

# Shared look & feel for all charts
CHART_TEMPLATE = "plotly_white"
CHART_HEIGHT = 420
COLOR_SEQUENCE = px.colors.qualitative.Set2


# ======================================================
# INTERNAL HELPERS
# ======================================================

def _run_query(query, label, params=()):
    """Execute a query and return a DataFrame; logs timing and any DB error."""
    started = time.perf_counter()

    try:
        with db_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
    except sqlite3.Error:
        logger.exception("Analytics query failed: %s", label)
        raise
    except pd.errors.DatabaseError as exc:
        # pandas wraps SQL errors; surface them as sqlite3 errors so callers
        # (and the Streamlit pages) only need to handle one exception type.
        logger.exception("Analytics query failed: %s", label)
        raise sqlite3.DatabaseError(str(exc)) from exc

    logger.debug(
        "Analytics query '%s' returned %d row(s) in %.1f ms",
        label, len(df), (time.perf_counter() - started) * 1000,
    )
    return df


def _empty_figure(title, message="No data available"):
    """A blank figure with a centred message, used when a query returns no rows."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper", x=0.5, y=0.5,
        showarrow=False, font={"size": 16},
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(
        title=title, template=CHART_TEMPLATE, height=CHART_HEIGHT
    )
    return fig


def _style(fig):
    """Apply the shared layout to a figure."""
    fig.update_layout(
        template=CHART_TEMPLATE,
        height=CHART_HEIGHT,
        margin={"l": 20, "r": 20, "t": 60, "b": 20},
    )
    return fig


# ======================================================
# DATA LAYER
# ======================================================

def costume_status_df():
    return _run_query(
        """
        SELECT COALESCE(status, 'Unknown') AS status, COUNT(*) AS count
        FROM costumes
        GROUP BY COALESCE(status, 'Unknown')
        ORDER BY count DESC
        """,
        "costume_status",
    )


def assignments_by_scene_df():
    return _run_query(
        """
        SELECT s.scene_name, COUNT(a.assignment_id) AS total_assignments
        FROM scenes s
        LEFT JOIN assignments a ON a.scene_id = s.scene_id
        GROUP BY s.scene_id, s.scene_name
        ORDER BY s.scene_id
        """,
        "assignments_by_scene",
    )


def costume_categories_df():
    return _run_query(
        """
        SELECT category, COUNT(*) AS count
        FROM costumes
        GROUP BY category
        ORDER BY count DESC
        """,
        "costume_categories",
    )


def alteration_trend_df():
    df = _run_query(
        """
        SELECT alteration_date, COUNT(*) AS total_alterations
        FROM alterations
        WHERE alteration_date IS NOT NULL
        GROUP BY alteration_date
        ORDER BY alteration_date
        """,
        "alteration_trend",
    )

    # Real dates give a proper time axis; unparseable values are dropped
    df["alteration_date"] = pd.to_datetime(df["alteration_date"], errors="coerce")
    return df.dropna(subset=["alteration_date"])


def alteration_types_df():
    return _run_query(
        """
        SELECT alteration_type, COUNT(*) AS total
        FROM alterations
        GROUP BY alteration_type
        ORDER BY total DESC
        """,
        "alteration_types",
    )


def tailor_workload_df():
    return _run_query(
        """
        SELECT tailor_name, COUNT(*) AS total
        FROM alterations
        GROUP BY tailor_name
        ORDER BY total DESC
        """,
        "tailor_workload",
    )


def performer_workload_df():
    return _run_query(
        """
        SELECT p.performer_name, COUNT(a.assignment_id) AS assignment_count
        FROM performers p
        LEFT JOIN assignments a ON a.performer_id = p.performer_id
        GROUP BY p.performer_id, p.performer_name
        ORDER BY assignment_count DESC, p.performer_name
        """,
        "performer_workload",
    )


def get_kpi_summary():
    """
    Headline numbers for the top of the dashboard.

    Returns a dictionary with: total_costumes, available_costumes,
    missing_costumes, in_repair_costumes, availability_rate (percent),
    total_assignments, total_alterations, total_value.
    """
    try:
        with db_connection() as conn:
            total, available, missing, repair, value = conn.execute(
                """
                SELECT
                    COUNT(*),
                    COALESCE(SUM(status = 'Available'), 0),
                    COALESCE(SUM(status = 'Missing'), 0),
                    COALESCE(SUM(status = 'Repair'), 0),
                    COALESCE(SUM(estimated_value), 0)
                FROM costumes
                """
            ).fetchone()

            assignments = conn.execute(
                "SELECT COUNT(*) FROM assignments"
            ).fetchone()[0]

            alterations = conn.execute(
                "SELECT COUNT(*) FROM alterations"
            ).fetchone()[0]
    except sqlite3.Error:
        logger.exception("Failed to compute KPI summary")
        raise

    kpis = {
        "total_costumes": total,
        "available_costumes": available,
        "missing_costumes": missing,
        "in_repair_costumes": repair,
        "availability_rate": round(available / total * 100, 1) if total else 0.0,
        "total_assignments": assignments,
        "total_alterations": alterations,
        "total_value": round(value, 2),
    }

    logger.info("KPI summary computed: %s", kpis)
    return kpis


# ======================================================
# CHART LAYER
# ======================================================

def costume_status_chart():
    title = "Costume Status Distribution"
    df = costume_status_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.pie(
        df, names="status", values="count", title=title, hole=0.4,
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_traces(textinfo="label+value+percent")
    return _style(fig)


def assignment_by_scene_chart():
    title = "Assignments per Scene"
    df = assignments_by_scene_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.bar(
        df, x="scene_name", y="total_assignments", title=title,
        color="scene_name", text="total_assignments",
        color_discrete_sequence=COLOR_SEQUENCE,
        labels={"scene_name": "Scene", "total_assignments": "Assignments"},
    )
    fig.update_layout(showlegend=False)
    return _style(fig)


def costume_categories_chart():
    title = "Costume Categories"
    df = costume_categories_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    # go.Treemap is used instead of px.treemap(path=...): plotly express loads
    # pyarrow's compute engine for that, which is blocked on some locked-down
    # Windows machines (Application Control policies).
    fig = go.Figure(
        go.Treemap(
            labels=df["category"].tolist(),
            parents=[""] * len(df),
            values=df["count"].tolist(),
            textinfo="label+value",
            marker={"colors": COLOR_SEQUENCE[: len(df)] * (len(df) // len(COLOR_SEQUENCE) + 1)},
        )
    )
    fig.update_layout(title=title)
    return _style(fig)


def alteration_trend_chart():
    title = "Alteration Trends Over Time"
    df = alteration_trend_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.line(
        df, x="alteration_date", y="total_alterations", title=title,
        markers=True,
        labels={"alteration_date": "Date", "total_alterations": "Alterations"},
    )
    return _style(fig)


def alteration_types_chart():
    title = "Alterations by Type"
    df = alteration_types_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.bar(
        df, x="total", y="alteration_type", orientation="h", title=title,
        color="alteration_type", text="total",
        color_discrete_sequence=COLOR_SEQUENCE,
        labels={"total": "Alterations", "alteration_type": "Type"},
    )
    fig.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
    return _style(fig)


def tailor_workload_chart():
    title = "Tailor Workload (Alterations)"
    df = tailor_workload_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.bar(
        df, x="tailor_name", y="total", title=title,
        color="tailor_name", text="total",
        color_discrete_sequence=COLOR_SEQUENCE,
        labels={"tailor_name": "Tailor", "total": "Alterations"},
    )
    fig.update_layout(showlegend=False)
    return _style(fig)


def performer_workload_chart():
    title = "Performer Workload (Assignments)"
    df = performer_workload_df()

    if df.empty:
        logger.warning("No data for chart: %s", title)
        return _empty_figure(title)

    fig = px.bar(
        df, x="performer_name", y="assignment_count", title=title,
        color="performer_name", text="assignment_count",
        color_discrete_sequence=COLOR_SEQUENCE,
        labels={"performer_name": "Performer", "assignment_count": "Assignments"},
    )
    fig.update_layout(showlegend=False)
    return _style(fig)
