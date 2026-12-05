import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules.database import get_connection


def costume_status_chart():

    conn = get_connection()

    df = pd.read_sql("""
        SELECT
            status,
            COUNT(*) as total
        FROM costumes
        GROUP BY status
    """, conn)

    conn.close()

    fig = px.pie(
        df,
        names="status",
        values="total",
        title="Costume Status Distribution",
        hole=0.4
    )

    return fig


def assignment_by_scene_chart():

    conn = get_connection()

    df = pd.read_sql("""
        SELECT
            s.scene_name,
            COUNT(*) as assignments
        FROM assignments a
        JOIN scenes s
        ON s.scene_id = a.scene_id
        GROUP BY s.scene_name
    """, conn)

    conn.close()

    fig = px.bar(
        df,
        x="scene_name",
        y="assignments",
        color="assignments",
        title="Assignments Per Scene"
    )

    return fig


def costume_categories_chart():

    conn = get_connection()

    df = pd.read_sql("""
        SELECT
            category,
            COUNT(*) as total
        FROM costumes
        GROUP BY category
    """, conn)

    conn.close()

    fig = px.treemap(
        df,
        path=["category"],
        values="total",
        title="Costume Categories"
    )

    return fig


def alteration_trend_chart():

    conn = get_connection()

    df = pd.read_sql("""
        SELECT
            alteration_date,
            COUNT(*) as alterations
        FROM alterations
        GROUP BY alteration_date
        ORDER BY alteration_date
    """, conn)

    conn.close()

    fig = px.line(
        df,
        x="alteration_date",
        y="alterations",
        markers=True,
        title="Alteration Activity Trend"
    )

    return fig


def performer_workload_chart():

    conn = get_connection()

    df = pd.read_sql("""
        SELECT
            p.performer_name,
            COUNT(*) as assignments

        FROM assignments a

        JOIN performers p
        ON p.performer_id = a.performer_id

        GROUP BY p.performer_name

        ORDER BY assignments DESC

        LIMIT 10
    """, conn)

    conn.close()

    fig = px.bar(
        df,
        x="performer_name",
        y="assignments",
        title="Top 10 Most Assigned Performers"
    )

    return fig