"""Database queries and name resolution for continuity checks."""

import re

from modules.database import get_connection


_REQUEST_WORDS = {
    "a", "about", "across", "and", "check", "continuity", "costume",
    "costumes", "for", "in", "is", "me", "of", "performer",
    "performers", "please", "scene", "scenes", "show", "the", "to",
    "verify", "what", "who", "with",
}


def _normalize(value):
    """Normalize text for case- and punctuation-insensitive matching."""
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").casefold()))


def get_performers():
    """Return every performer in the database, ordered by name.

    There is deliberately no hardcoded performer count or SQL LIMIT, so the
    continuity UI reflects additions and removals in the performers table.
    """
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

    # If no full alias is present, accept distinctive name/role tokens. Shared
    # tokens produce a clarification instead of an arbitrary match.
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


def get_continuity_by_performer(performer_id):
    """Return scene, costume, and inventory status for a performer ID."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT s.scene_name, c.costume_name, COALESCE(c.status, 'Unknown')
            FROM assignments AS a
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE a.performer_id = ?
            ORDER BY s.scene_id, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()
    finally:
        conn.close()


def verify_continuity(actor):
    """Backward-compatible name-based lookup returning scene/costume pairs."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT s.scene_name, c.costume_name
            FROM assignments AS a
            JOIN performers AS p ON p.performer_id = a.performer_id
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE p.performer_name = ? COLLATE NOCASE
            ORDER BY s.scene_id
            """,
            ((actor or "").strip(),),
        ).fetchall()
    finally:
        conn.close()
