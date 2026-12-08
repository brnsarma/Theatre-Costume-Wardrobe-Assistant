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


# ======================================================
# WRITE OPERATIONS
# ======================================================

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


def add_alteration(costume, tailor, alteration_type, remarks="", alteration_date=None):
    """
    Record a new alteration for an existing costume.

    Parameters
    ----------
    costume          Costume name (case-insensitive, must exist).
    tailor           Name of the tailor who did the work.
    alteration_type  e.g. "Hem Repair".
    remarks          Optional free-text notes.
    alteration_date  'YYYY-MM-DD' string or date; defaults to today.

    Returns the new alteration_id. Raises AlterationError on invalid input.
    """
    costume = _clean(costume)
    tailor = _clean(tailor)
    alteration_type = _clean(alteration_type)
    remarks = _clean(remarks)

    if not costume:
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

    try:
        when = _validate_date(alteration_date)
    except AlterationError as exc:
        logger.warning("Rejected alteration for '%s': %s", costume, exc)
        raise

    try:
        with db_connection(commit=True) as conn:
            row = conn.execute(
                "SELECT costume_id FROM costumes WHERE LOWER(costume_name) = LOWER(?)",
                (costume,),
            ).fetchone()

            if row is None:
                raise AlterationError(f"Costume '{costume}' was not found.")

            cursor = conn.execute(
                """
                INSERT INTO alterations
                    (costume_id, alteration_date, tailor_name, alteration_type, remarks)
                VALUES (?, ?, ?, ?, ?)
                """,
                (row[0], when, tailor, alteration_type, remarks),
            )
            new_id = cursor.lastrowid
    except AlterationError as exc:
        logger.warning("Rejected alteration for '%s': %s", costume, exc)
        raise
    except sqlite3.Error:
        logger.exception("Failed to save alteration for '%s'", costume)
        raise

    logger.info(
        "Added alteration #%s: costume='%s', type='%s', tailor='%s', date=%s",
        new_id, costume, alteration_type, tailor, when,
    )
    return new_id
