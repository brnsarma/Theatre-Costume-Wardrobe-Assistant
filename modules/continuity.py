"""Performer resolution and costume continuity queries."""

import re

from modules.database import get_connection


# Terms used in a request rather than as performer/role identifiers. Removing
# these lets the resolver understand short references such as "for Emma".
_REQUEST_WORDS = {
    "a", "about", "across", "and", "check", "continuity", "costume",
    "costumes", "for", "in", "is", "me", "of", "performer",
    "performers", "please", "scene", "scenes", "show", "the", "to",
    "verify", "what", "who", "with",
}


def _normalize(value):
    """Normalize names and user text for case- and punctuation-insensitive matching."""
    return " ".join(re.findall(r"[a-z0-9]+", (value or "").casefold()))


def get_performers():
    """Return performers as dictionaries containing id, name, and role."""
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
            {"performer_id": row[0], "performer_name": row[1], "role_name": row[2]}
            for row in rows
        ]
    finally:
        conn.close()


def resolve_performer(query):
    """Resolve a full/partial performer or role reference.

    Returns a dictionary with status (``found``, ``ambiguous``, ``missing``,
    or ``not_found``), a performer when found, and candidate performers when
    the request is ambiguous. Partial tokens intentionally produce a
    clarification rather than silently selecting among multiple people.
    """
    normalized_query = _normalize(query)
    if not normalized_query:
        return {"status": "missing", "performer": None, "candidates": []}

    performers = get_performers()
    matched = []

    # Prefer full names/roles that occur as a phrase in the user's request.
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

    # If no full alias was present, allow a distinctive partial name or role
    # token. Shared first names/roles remain ambiguous and require clarification.
    if not matched:
        query_tokens = {
            token for token in normalized_query.split()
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
    """Return scene, assigned costume, and current inventory status per assignment."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT s.scene_name, c.costume_name, COALESCE(c.status, 'Unknown')
            FROM assignments AS a
            JOIN performers AS p ON p.performer_id = a.performer_id
            JOIN costumes AS c ON c.costume_id = a.costume_id
            JOIN scenes AS s ON s.scene_id = a.scene_id
            WHERE p.performer_id = ?
            ORDER BY s.scene_id, c.costume_name COLLATE NOCASE
            """,
            (performer_id,),
        ).fetchall()
    finally:
        conn.close()


def verify_continuity(actor):
    """Backward-compatible name-based continuity lookup.

    Returns an empty list for unknown or ambiguous references; new callers
    should use ``resolve_performer`` to provide an appropriate clarification.
    """
    result = resolve_performer(actor)
    if result["status"] != "found":
        return []
    return get_continuity_by_performer(result["performer"]["performer_id"])
