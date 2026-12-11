"""
Alteration module.

Read and write access to costume alteration history:

- get_alterations()                 history rows for one costume (used by the chatbot)
- get_alteration_history()          the same history as a list of dictionaries
- get_costumes_with_alterations()   costume names that have at least one record
- get_all_costume_names()           every costume name
- get_alteration_summary()          totals, breakdown by type/tailor, latest date
- get_tailor_workload()             number of alterations per tailor
- get_alteration_details()          enriched records (asset tag, performer, status, cost)
- add_alteration()                  validated insert of a new alteration record
"""

import sqlite3
from datetime import date, datetime

from modules.database import db_connection, get_connection, get_table_columns
from modules.logger import get_logger

logger = get_logger(__name__)

DATE_FORMAT = "%Y-%m-%d"

COMMON_ALTERATION_TYPES = [
    "Sleeve Adjustment",
    "Hem Repair",
    "Button Replacement",
    "Size Adjustment",
    "Zipper Replacement",
    "Color Touch-up",
]

ALTERATION_STATUSES = ("Requested", "In Progress", "Completed")

MAX_TEXT_LENGTH = 200
MAX_REMARKS_LENGTH = 500


class AlterationError(ValueError):
    """Raised when an alteration record fails validation."""


def _clean(value):
    """Return a stripped string, or '' for None / non-text input."""
    if value is None:
        return ""
    return str(value).strip()


def get_alterations(costume):
    """
    Return the alteration history of a costume, newest first.

    Each row is a tuple: (alteration_date, tailor_name, alteration_type, remarks).
    The costume name is matched case-insensitively. An empty list is returned
    when the costume is blank, unknown, or has no alterations.
    """
    costume = _clean(costume)

    if not costume:
        logger.warning("get_alterations called without a costume name")
        return []

    query = """
        SELECT
            a.alteration_date,
            a.tailor_name,
            a.alteration_type,
            a.remarks
        FROM alterations a
        JOIN costumes c ON c.costume_id = a.costume_id
        WHERE LOWER(c.costume_name) = LOWER(?)
        ORDER BY a.alteration_date DESC, a.alteration_id DESC
    """

    try:
        with db_connection() as conn:
            rows = conn.execute(query, (costume,)).fetchall()
    except sqlite3.Error:
        logger.exception("Failed to fetch alterations for '%s'", costume)
        raise

    logger.info("Fetched %d alteration(s) for '%s'", len(rows), costume)
    return rows


def get_alteration_history(costume):
    """Same data as get_alterations(), as a list of dictionaries."""
    keys = ("date", "tailor", "type", "remarks")
    return [dict(zip(keys, row)) for row in get_alterations(costume)]


def get_costumes_with_alterations():
    """Return a sorted list of costume names that have alteration records."""
    query = """
        SELECT DISTINCT c.costume_name
        FROM costumes c
        JOIN alterations a ON a.costume_id = c.costume_id
        ORDER BY c.costume_name
    """

    try:
        with db_connection() as conn:
            rows = conn.execute(query).fetchall()
    except sqlite3.Error:
        logger.exception("Failed to list costumes with alterations")
        raise

    names = [row[0] for row in rows]
    logger.debug("%d costume(s) have alteration records", len(names))
    return names


def get_all_costume_names():
    """Return every costume name (used for the 'add alteration' form)."""
    try:
        with db_connection() as conn:
            rows = conn.execute(
                "SELECT costume_name FROM costumes ORDER BY costume_name"
            ).fetchall()
    except sqlite3.Error:
        logger.exception("Failed to list costume names")
        raise

    return [row[0] for row in rows]


def get_alteration_summary(costume=None):
    """
    Summarise alteration activity, for one costume or for the whole wardrobe.

    Returns a dictionary:
        {
            "total": int,
            "latest_date": str | None,
            "by_type": {type: count, ...},      # most frequent first
            "by_tailor": {tailor: count, ...},  # most active first
        }
    """
    costume = _clean(costume)

    where = "WHERE LOWER(c.costume_name) = LOWER(?)" if costume else ""
    params = (costume,) if costume else ()

    base = f"""
        FROM alterations a
        JOIN costumes c ON c.costume_id = a.costume_id
        {where}
    """

    try:
        with db_connection() as conn:
            total, latest = conn.execute(
                f"SELECT COUNT(*), MAX(a.alteration_date) {base}", params
            ).fetchone()

            by_type = conn.execute(
                f"""SELECT a.alteration_type, COUNT(*) AS n {base}
                    GROUP BY a.alteration_type
                    ORDER BY n DESC, a.alteration_type""",
                params,
            ).fetchall()

            by_tailor = conn.execute(
                f"""SELECT a.tailor_name, COUNT(*) AS n {base}
                    GROUP BY a.tailor_name
                    ORDER BY n DESC, a.tailor_name""",
                params,
            ).fetchall()
    except sqlite3.Error:
        logger.exception("Failed to build alteration summary")
        raise

    summary = {
        "total": total,
        "latest_date": latest,
        "by_type": dict(by_type),
        "by_tailor": dict(by_tailor),
    }

    logger.info(
        "Alteration summary built (scope=%s, total=%d)",
        costume or "all costumes",
        total,
    )
    return summary


def get_tailor_workload():
    """Return [(tailor_name, alteration_count), ...], busiest tailor first."""
    return list(get_alteration_summary()["by_tailor"].items())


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


def _validate_date(value):
    """Return a YYYY-MM-DD string; raise AlterationError if invalid or in the future."""
    if value is None or _clean(value) == "":
        return date.today().strftime(DATE_FORMAT)

    if isinstance(value, datetime):
        parsed = value.date()
    elif isinstance(value, date):
        parsed = value
    else:
        try:
            parsed = datetime.strptime(_clean(value), DATE_FORMAT).date()
        except ValueError:
            raise AlterationError(
                f"Invalid date '{value}'. Use the format YYYY-MM-DD."
            ) from None

    if parsed > date.today():
        raise AlterationError("Alteration date cannot be in the future.")

    return parsed.strftime(DATE_FORMAT)


def add_alteration(
    costume=None,
    tailor=None,
    alteration_type=None,
    remarks="",
    alteration_date=None,
    performer_id=None,
    status="Completed",
    cost=0.0,
    *,
    costume_id=None,
    tailor_name=None,
):
    """
    Record a new alteration for an existing costume.

    Parameters
    ----------
    costume          Costume name (case-insensitive, must exist).
    tailor           Name of the tailor who did the work.
    costume_id       Alternative to ``costume``: look the costume up by id.
    tailor_name      Alias for ``tailor`` (keyword form).
    alteration_type  e.g. "Hem Repair".
    remarks          Optional free-text notes.
    alteration_date  'YYYY-MM-DD' string or date; defaults to today.
    performer_id     Optional performer the work was fitted for.
    status           'Requested', 'In Progress' or 'Completed' (default).
    cost             Optional non-negative cost.

    Returns the new alteration_id. Raises AlterationError on invalid input.
    """
    costume = _clean(costume)
    tailor = _clean(tailor if tailor is not None else tailor_name)
    alteration_type = _clean(alteration_type)
    remarks = _clean(remarks)
    label = costume or f"#{costume_id}"

    if not costume and costume_id is None:
        raise AlterationError("Costume name is required.")
    if not tailor:
        raise AlterationError("Tailor name is required.")
    if not alteration_type:
        raise AlterationError("Alteration type is required.")
    if len(tailor) > MAX_TEXT_LENGTH or len(alteration_type) > MAX_TEXT_LENGTH:
        raise AlterationError(
            f"Tailor and type must be at most {MAX_TEXT_LENGTH} characters."
        )
    if len(remarks) > MAX_REMARKS_LENGTH:
        raise AlterationError(
            f"Remarks must be at most {MAX_REMARKS_LENGTH} characters."
        )
    if status not in ALTERATION_STATUSES:
        raise AlterationError(
            "Status must be one of: " + ", ".join(ALTERATION_STATUSES) + "."
        )
    try:
        cost = float(cost)
    except (TypeError, ValueError):
        raise AlterationError("Cost must be a number.") from None
    if cost < 0:
        raise AlterationError("Cost cannot be negative.")

    try:
        when = _validate_date(alteration_date)
    except AlterationError as exc:
        logger.warning("Rejected alteration for '%s': %s", label, exc)
        raise

    try:
        with db_connection(commit=True) as conn:
            if costume_id is not None and not costume:
                row = conn.execute(
                    "SELECT costume_id FROM costumes WHERE costume_id = ?",
                    (costume_id,),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT costume_id FROM costumes WHERE LOWER(costume_name) = LOWER(?)",
                    (costume,),
                ).fetchone()

            if row is None:
                raise AlterationError(f"Costume '{label}' was not found.")

            cursor = conn.execute(
                """
                INSERT INTO alterations
                    (costume_id, performer_id, alteration_date, tailor_name,
                     alteration_type, status, cost, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (row[0], performer_id, when, tailor, alteration_type,
                 status, cost, remarks),
            )
            new_id = cursor.lastrowid
    except AlterationError as exc:
        logger.warning("Rejected alteration for '%s': %s", label, exc)
        raise
    except sqlite3.Error:
        logger.exception("Failed to save alteration for '%s'", label)
        raise

    logger.info(
        "Added alteration #%s: costume='%s', type='%s', tailor='%s', date=%s",
        new_id, label, alteration_type, tailor, when,
    )
    return int(new_id)
