"""Database queries and name resolution for assignment lookups."""

import re
from modules.database import get_connection

_REQUEST_WORDS = {
    "a", "about", "actor", "actors", "assignment", "assignments",
    "costume", "costumes", "wear", "wears", "and", "for", "get", 
    "in", "is", "me", "of", "performer", "performers", "does",
    "please", "show", "the", "to", "what", "who", "with",
}


def _normalize(value):
    """Normalize text for case- and punctuation-insensitive matching."""
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").casefold()))


def get_performers():
    """Return every performer in the database."""
    conn = get_connection()
    try:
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


def resolve_performer(query):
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

            for alias in (
                performer["performer_name"],
                performer["role_name"],
            ):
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


def get_assignments_by_performer(performer_id):
    """Return assignments for a performer ID."""
    conn = get_connection()
    try:
        return conn.execute(
            """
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
            WHERE a.performer_id = ?
            ORDER BY s.scene_id, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()
    finally:
        conn.close()


def get_assignment(actor_name):
    """Backward-compatible name-based lookup."""
    conn = get_connection()
    try:
        return conn.execute(
            """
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
            WHERE p.performer_name = ? COLLATE NOCASE
            ORDER BY s.scene_id
            """,
            ((actor_name or "").strip(),),
        ).fetchall()
    finally:
        conn.close()

def get_assignments_by_costume(costume_name):
    """Return assignments for a given costume name."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT
                p.performer_name,
                c.costume_name,
                s.scene_name
            FROM assignments AS a
            JOIN performers AS p ON p.performer_id = a.performer_id
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE c.costume_name = ? COLLATE NOCASE
            ORDER BY s.scene_id, p.performer_name COLLATE NOCASE
            """,
            ((costume_name or "").strip(),),
        ).fetchall()
    finally:
        conn.close()
