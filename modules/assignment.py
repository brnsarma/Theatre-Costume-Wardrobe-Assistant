"""Database queries and name resolution for assignment lookups."""

import re

from modules.database import get_connection, get_table_columns, table_exists

_REQUEST_WORDS = {
    "a", "about", "actor", "actors", "assignment", "assignments",
    "costume", "costumes", "wear", "wears", "and", "for", "get",
    "in", "is", "me", "of", "performer", "performers", "does",
    "please", "show", "the", "to", "what", "who", "with",
}


def _normalize(value: str | None) -> str:
    """Normalize text for case- and punctuation-insensitive matching."""
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").casefold()))


def get_performers() -> list[dict]:
    """Return every performer in the database with normalized role and size metadata."""
    conn = get_connection()
    try:
        cols = get_table_columns(conn, "performers")
        has_roles = table_exists(conn, "roles") and "role_id" in cols
        size_expr = "p.size" if "size" in cols else "NULL"
        avail_expr = "p.availability_status" if "availability_status" in cols else "'Available'"

        if has_roles:
            rows = conn.execute(
                f"""
                SELECT
                    p.performer_id,
                    p.performer_name,
                    COALESCE(r.role_name, p.role_name) AS role_name,
                    {size_expr} AS size,
                    {avail_expr} AS availability_status
                FROM performers AS p
                LEFT JOIN roles AS r ON r.role_id = p.role_id
                ORDER BY p.performer_name COLLATE NOCASE
                """
            ).fetchall()
        else:
            rows = conn.execute(
                f"""
                SELECT
                    performer_id,
                    performer_name,
                    role_name,
                    {size_expr} AS size,
                    {avail_expr} AS availability_status
                FROM performers
                ORDER BY performer_name COLLATE NOCASE
                """
            ).fetchall()

        return [
            {
                "performer_id": row[0],
                "performer_name": row[1],
                "role_name": row[2],
                "size": row[3],
                "availability_status": row[4],
            }
            for row in rows
        ]
    finally:
        conn.close()


def resolve_performer(query: str) -> dict:
    """Resolve a performer name or role from user input."""
    normalized_query = _normalize(query)

    if not normalized_query:
        return {"status": "missing", "performer": None, "candidates": []}

    performers = get_performers()
    matched = []

    for performer in performers:
        aliases = (
            performer["performer_name"],
            performer["role_name"],
        )

        if any(
            re.search(
                rf"(?:^| ){re.escape(_normalize(alias))}(?:$| )",
                normalized_query,
            )
            for alias in aliases
            if _normalize(alias)
        ):
            matched.append(performer)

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
        return {
            "status": "ambiguous",
            "performer": None,
            "candidates": matched,
        }

    return {
        "status": "found",
        "performer": matched[0],
        "candidates": [],
    }


def get_assignments_by_performer(performer_id: int) -> list[tuple[str, str, str]]:
    """Return active (performer_name, costume_name, scene_name) assignments for a performer ID."""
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
            SELECT
                p.performer_name,
                c.costume_name,
                s.scene_name
            FROM assignments AS a
            JOIN performers AS p
                ON p.performer_id = a.performer_id
            JOIN costumes AS c
                ON c.costume_id = a.costume_id
            JOIN scenes AS s
                ON s.scene_id = a.scene_id
            WHERE a.performer_id = ? {status_filter}
            ORDER BY {order_col}, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()
    finally:
        conn.close()


def get_assignment_details_by_performer(performer_id: int) -> list[dict]:
    """Return detailed assignment records including asset tags, sizes, role, and status."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                a.assignment_id,
                p.performer_name,
                COALESCE(r.role_name, p.role_name) AS role_name,
                p.size AS performer_size,
                c.costume_name,
                c.asset_tag,
                c.size AS costume_size,
                c.status AS inventory_status,
                s.act_number,
                s.scene_order,
                s.scene_name,
                a.assignment_status,
                a.assignment_date,
                COALESCE(a.notes, '') AS notes
            FROM assignments AS a
            JOIN performers AS p
                ON p.performer_id = a.performer_id
            LEFT JOIN roles AS r
                ON r.role_id = COALESCE(a.role_id, p.role_id)
            JOIN costumes AS c
                ON c.costume_id = a.costume_id
            JOIN scenes AS s
                ON s.scene_id = a.scene_id
            WHERE a.performer_id = ?
            ORDER BY s.scene_order, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()

        results = []
        for row in rows:
            p_size = row[3]
            c_size = row[6]
            size_match = (
                "Match"
                if (p_size and c_size and p_size == c_size)
                else ("Unknown" if not p_size or not c_size else f"Mismatch ({p_size} vs {c_size})")
            )
            results.append({
                "assignment_id": row[0],
                "performer_name": row[1],
                "role_name": row[2],
                "performer_size": p_size or "N/A",
                "costume_name": row[4],
                "asset_tag": row[5],
                "costume_size": c_size or "N/A",
                "size_match": size_match,
                "inventory_status": row[7],
                "act_number": row[8],
                "scene_order": row[9],
                "scene_name": row[10],
                "assignment_status": row[11],
                "assignment_date": row[12],
                "notes": row[13],
            })
        return results
    finally:
        conn.close()


def get_assignment_size_mismatches() -> list[dict]:
    """Return active assignments where the performer size differs from the costume size."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                p.performer_name,
                COALESCE(r.role_name, p.role_name) AS role_name,
                p.size AS performer_size,
                c.asset_tag,
                c.costume_name,
                c.size AS costume_size,
                s.scene_name,
                a.assignment_status
            FROM assignments AS a
            JOIN performers AS p ON p.performer_id = a.performer_id
            LEFT JOIN roles AS r ON r.role_id = COALESCE(a.role_id, p.role_id)
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE a.assignment_status != 'Cancelled'
              AND p.size IS NOT NULL
              AND c.size IS NOT NULL
              AND p.size != c.size
            ORDER BY s.scene_order, p.performer_name COLLATE NOCASE
            """
        ).fetchall()

        return [
            {
                "performer_name": row[0],
                "role_name": row[1],
                "performer_size": row[2],
                "asset_tag": row[3],
                "costume_name": row[4],
                "costume_size": row[5],
                "scene_name": row[6],
                "assignment_status": row[7],
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_assignment(actor_name: str) -> list[tuple[str, str, str]]:
    """Backward-compatible name-based lookup."""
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
            SELECT
                p.performer_name,
                c.costume_name,
                s.scene_name
            FROM assignments AS a
            JOIN performers AS p
                ON p.performer_id = a.performer_id
            JOIN costumes AS c
                ON c.costume_id = a.costume_id
            JOIN scenes AS s
                ON s.scene_id = a.scene_id
            WHERE p.performer_name = ? COLLATE NOCASE {status_filter}
            ORDER BY {order_col}, c.costume_name COLLATE NOCASE
            """,
            ((actor_name or "").strip(),),
        ).fetchall()
    finally:
        conn.close()
