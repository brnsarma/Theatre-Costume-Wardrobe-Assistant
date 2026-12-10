"""Database queries, name resolution, and review tracking for continuity checks."""

import re

from modules.database import get_connection, get_table_columns, table_exists

_REQUEST_WORDS = {
    "a", "about", "across", "and", "check", "continuity", "costume",
    "costumes", "for", "in", "is", "me", "of", "performer",
    "performers", "please", "scene", "scenes", "show", "the", "to",
    "verify", "what", "who", "with",
}


def _normalize(value: str | None) -> str:
    """Normalize text for case- and punctuation-insensitive matching."""
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").casefold()))


def get_performers() -> list[dict]:
    """Return every performer in the database, ordered by name.

    Works seamlessly against both the full relational schema (joining roles)
    and minimal unit-test SQLite fixtures.
    """
    conn = get_connection()
    try:
        cols = get_table_columns(conn, "performers")
        has_roles = table_exists(conn, "roles") and "role_id" in cols

        if has_roles:
            rows = conn.execute(
                """
                SELECT
                    p.performer_id,
                    p.performer_name,
                    COALESCE(r.role_name, p.role_name) AS role_name
                FROM performers AS p
                LEFT JOIN roles AS r ON r.role_id = p.role_id
                ORDER BY p.performer_name COLLATE NOCASE
                """
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT performer_id, performer_name, role_name
                FROM performers
                ORDER BY performer_name COLLATE NOCASE
                """
            ).fetchall()

        return [
            {
                "performer_id": row[0],
                "performer_name": row[1],
                "role_name": row[2],
            }
            for row in rows
        ]
    finally:
        conn.close()


def resolve_performer(query: str) -> dict:
    """Resolve a performer or character/role mentioned in a query.

    Returns a mapping with status ``found``, ``ambiguous``, ``missing``, or
    ``not_found``. Ambiguous partial names return candidate performer records
    rather than silently selecting one.
    """
    normalized_query = _normalize(query)
    if not normalized_query:
        return {"status": "missing", "performer": None, "candidates": []}

    performers = get_performers()
    matched = []

    # Prefer complete performer or role names when they occur as a phrase.
    for performer in performers:
        aliases = (performer["performer_name"], performer["role_name"])
        if any(
            re.search(
                rf"(?:^| ){re.escape(_normalize(alias))}(?:$| )",
                normalized_query,
            )
            for alias in aliases
            if _normalize(alias)
        ):
            matched.append(performer)

    # If no full alias is present, accept distinctive name/role tokens.
    if not matched:
        query_tokens = {
            token
            for token in normalized_query.split()
            if token not in _REQUEST_WORDS and len(token) > 1
        }
        if not query_tokens:
            return {"status": "missing", "performer": None, "candidates": []}

        for performer in performers:
            alias_tokens = set()
            for alias in (performer["performer_name"], performer["role_name"]):
                alias_tokens.update(_normalize(alias).split())
            if query_tokens & alias_tokens:
                matched.append(performer)

    if not matched:
        return {"status": "not_found", "performer": None, "candidates": []}
    if len(matched) > 1:
        return {"status": "ambiguous", "performer": None, "candidates": matched}
    return {"status": "found", "performer": matched[0], "candidates": []}


def get_continuity_by_performer(performer_id: int) -> list[tuple[str, str, str]]:
    """Return (scene_name, costume_name, inventory_status) for a performer ID."""
    conn = get_connection()
    try:
        assign_cols = get_table_columns(conn, "assignments")
        scene_cols = get_table_columns(conn, "scenes")
        status_filter = (
            "AND COALESCE(a.assignment_status, 'Assigned') != 'Cancelled'"
            if "assignment_status" in assign_cols
            else ""
        )
        order_col = "s.scene_order" if "scene_order" in scene_cols else "s.scene_id"

        return conn.execute(
            f"""
            SELECT s.scene_name, c.costume_name, COALESCE(c.status, 'Unknown')
            FROM assignments AS a
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE a.performer_id = ? {status_filter}
            ORDER BY {order_col}, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()
    finally:
        conn.close()


def get_continuity_timeline_details(performer_id: int) -> list[dict]:
    """Return enriched continuity records including quick-change and review status."""
    conn = get_connection()
    try:
        has_reviews = table_exists(conn, "continuity_reviews")
        if has_reviews:
            rows = conn.execute(
                """
                SELECT
                    s.scene_id,
                    s.act_number,
                    s.scene_order,
                    s.scene_name,
                    s.quick_change_required,
                    c.costume_id,
                    c.asset_tag,
                    c.costume_name,
                    COALESCE(c.status, 'Unknown') AS inventory_status,
                    COALESCE(cr.review_status, 'Pending') AS review_status,
                    COALESCE(cr.reviewed_by, '') AS reviewed_by,
                    COALESCE(cr.review_date, '') AS review_date,
                    COALESCE(cr.notes, '') AS review_notes
                FROM assignments AS a
                JOIN costumes AS c ON c.costume_id = a.costume_id
                JOIN scenes AS s ON s.scene_id = a.scene_id
                LEFT JOIN continuity_reviews AS cr
                    ON cr.performer_id = a.performer_id AND cr.scene_id = a.scene_id
                WHERE a.performer_id = ?
                  AND a.assignment_status != 'Cancelled'
                ORDER BY s.scene_order, c.costume_name COLLATE NOCASE
                """,
                (performer_id,),
            ).fetchall()
        else:
            rows = []

        return [
            {
                "scene_id": row[0],
                "act_number": row[1],
                "scene_order": row[2],
                "scene_name": row[3],
                "quick_change_required": row[4],
                "costume_id": row[5],
                "asset_tag": row[6],
                "costume_name": row[7],
                "inventory_status": row[8],
                "review_status": row[9],
                "reviewed_by": row[10],
                "review_date": row[11],
                "review_notes": row[12],
            }
            for row in rows
        ]
    finally:
        conn.close()


def upsert_continuity_review(
    performer_id: int,
    scene_id: int,
    expected_costume_id: int | None,
    review_status: str,
    reviewed_by: str,
    review_date: str,
    notes: str = "",
) -> None:
    """Create or update a continuity review record for a performer and scene."""
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO continuity_reviews (
                performer_id, scene_id, expected_costume_id,
                review_status, reviewed_by, review_date, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(performer_id, scene_id) DO UPDATE SET
                expected_costume_id = excluded.expected_costume_id,
                review_status = excluded.review_status,
                reviewed_by = excluded.reviewed_by,
                review_date = excluded.review_date,
                notes = excluded.notes
            """,
            (
                performer_id,
                scene_id,
                expected_costume_id,
                review_status,
                reviewed_by.strip() or "Wardrobe Lead",
                review_date,
                notes.strip(),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def verify_continuity(actor: str) -> list[tuple[str, str]]:
    """Backward-compatible name-based lookup returning scene/costume pairs."""
    conn = get_connection()
    try:
        assign_cols = get_table_columns(conn, "assignments")
        scene_cols = get_table_columns(conn, "scenes")
        status_filter = (
            "AND COALESCE(a.assignment_status, 'Assigned') != 'Cancelled'"
            if "assignment_status" in assign_cols
            else ""
        )
        order_col = "s.scene_order" if "scene_order" in scene_cols else "s.scene_id"

        return conn.execute(
            f"""
            SELECT s.scene_name, c.costume_name
            FROM assignments AS a
            JOIN performers AS p ON p.performer_id = a.performer_id
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE p.performer_name = ? COLLATE NOCASE {status_filter}
            ORDER BY {order_col}
            """,
            ((actor or "").strip(),),
        ).fetchall()
    finally:
        conn.close()
