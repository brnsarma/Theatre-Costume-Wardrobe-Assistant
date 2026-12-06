"""Database queries used by the continuity checker."""

from modules.database import get_connection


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
