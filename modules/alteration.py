"""
Alteration module.

Read and write access to costume alteration history:

- get_alterations()                 history rows for one costume (used by the chatbot)
- get_alteration_history()          the same history as a list of dictionaries
- get_costumes_with_alterations()   costume names that have at least one record
- get_all_costume_names()           every costume name
- get_alteration_summary()          totals, breakdown by type/tailor, latest date
- get_tailor_workload()             number of alterations per tailor
- add_alteration()                  validated insert of a new alteration record
"""

import sqlite3
from datetime import date, datetime

from modules.database import db_connection
from modules.logger import get_logger

logger = get_logger(__name__)

DATE_FORMAT = "%Y-%m-%d"

# Suggested alteration types (used by the UI; any non-empty type is accepted)
COMMON_ALTERATION_TYPES = [
    "Sleeve Adjustment",
    "Hem Repair",
    "Button Replacement",
    "Size Adjustment",
    "Zipper Replacement",
    "Color Touch-up",
]

MAX_TEXT_LENGTH = 200
MAX_REMARKS_LENGTH = 500


class AlterationError(ValueError):
    """Raised when an alteration record fails validation."""


# ======================================================
# INTERNAL HELPERS
# ======================================================

def _clean(value):
    """Return a stripped string, or '' for None / non-text input."""
    if value is None:
        return ""
    return str(value).strip()


# ======================================================
# READ OPERATIONS
# ======================================================


def get_alterations(costume: str) -> list[tuple[str, str, str, str]]:
    """Return (alteration_date, tailor_name, alteration_type, remarks) for a costume."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT
                a.alteration_date,
                a.tailor_name,
                a.alteration_type,
                a.remarks
            FROM alterations AS a
            JOIN costumes AS c ON c.costume_id = a.costume_id
            WHERE c.costume_name = ? COLLATE NOCASE
            ORDER BY a.alteration_date DESC, a.alteration_id DESC
            """,
            ((costume or "").strip(),),
        ).fetchall()
    finally:
        conn.close()


def get_alteration_details(costume: str | None = None) -> list[dict]:
    """Return enriched alteration records including asset tag, fitted performer, status, and cost."""
    conn = get_connection()
    try:
        alt_cols = get_table_columns(conn, "alterations")
        costume_cols = get_table_columns(conn, "costumes")

        asset_expr = "c.asset_tag" if "asset_tag" in costume_cols else "''"
        status_expr = "a.status" if "status" in alt_cols else "'Completed'"
        cost_expr = "a.cost" if "cost" in alt_cols else "0.0"

        where_sql = "WHERE c.costume_name = ? COLLATE NOCASE" if costume else ""
        params = ((costume or "").strip(),) if costume else ()

        if "performer_id" in alt_cols:
            rows = conn.execute(
                f"""
                SELECT
                    a.alteration_id,
                    c.costume_name,
                    {asset_expr} AS asset_tag,
                    COALESCE(p.performer_name, 'Unassigned') AS performer_name,
                    a.alteration_date,
                    a.tailor_name,
                    a.alteration_type,
                    {status_expr} AS status,
                    {cost_expr} AS cost,
                    COALESCE(a.remarks, '') AS remarks
                FROM alterations AS a
                JOIN costumes AS c ON c.costume_id = a.costume_id
                LEFT JOIN performers AS p ON p.performer_id = a.performer_id
                {where_sql}
                ORDER BY a.alteration_date DESC, a.alteration_id DESC
                """,
                params,
            ).fetchall()
        else:
            rows = conn.execute(
                f"""
                SELECT
                    a.alteration_id,
                    c.costume_name,
                    {asset_expr} AS asset_tag,
                    'Unassigned' AS performer_name,
                    a.alteration_date,
                    a.tailor_name,
                    a.alteration_type,
                    {status_expr} AS status,
                    {cost_expr} AS cost,
                    COALESCE(a.remarks, '') AS remarks
                FROM alterations AS a
                JOIN costumes AS c ON c.costume_id = a.costume_id
                {where_sql}
                ORDER BY a.alteration_date DESC, a.alteration_id DESC
                """,
                params,
            ).fetchall()

        return [
            {
                "alteration_id": row[0],
                "costume_name": row[1],
                "asset_tag": row[2],
                "performer_name": row[3],
                "alteration_date": row[4],
                "tailor_name": row[5],
                "alteration_type": row[6],
                "status": row[7],
                "cost": row[8],
                "remarks": row[9],
            }
            for row in rows
        ]
    finally:
        conn.close()


def add_alteration(
    costume_id: int,
    tailor_name: str,
    alteration_type: str,
    alteration_date: str,
    performer_id: int | None = None,
    status: str = "Completed",
    cost: float = 0.0,
    remarks: str = "",
) -> int:
    """Insert a new alteration record and return its alteration_id."""
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO alterations (
                costume_id, performer_id, alteration_date,
                tailor_name, alteration_type, status, cost, remarks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                costume_id,
                performer_id,
                alteration_date,
                tailor_name.strip(),
                alteration_type.strip(),
                status,
                float(cost),
                remarks.strip(),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)
    finally:
        conn.close()
