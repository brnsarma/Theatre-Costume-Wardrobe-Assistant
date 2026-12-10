"""Entity extraction helpers backed by the SQLite wardrobe database."""

from modules.database import get_connection, get_table_columns


def extract_actor(query: str) -> str | None:
    """Extract a matching performer name from a natural-language query."""
    conn = get_connection()
    try:
        actors = conn.execute(
            """
            SELECT performer_name
            FROM performers
            ORDER BY LENGTH(performer_name) DESC
            """
        ).fetchall()
    finally:
        conn.close()

    query_lower = (query or "").lower()
    for (actor_name,) in actors:
        if actor_name and actor_name.lower() in query_lower:
            return actor_name

    return None


def extract_costume(query: str) -> str | None:
    """Extract a costume name from a query by matching costume_name or asset_tag."""
    conn = get_connection()
    try:
        cols = get_table_columns(conn, "costumes")
        if "asset_tag" in cols:
            items = conn.execute(
                """
                SELECT costume_name, asset_tag
                FROM costumes
                ORDER BY LENGTH(costume_name) DESC
                """
            ).fetchall()
        else:
            items = [
                (row[0], None)
                for row in conn.execute(
                    """
                    SELECT costume_name
                    FROM costumes
                    ORDER BY LENGTH(costume_name) DESC
                    """
                ).fetchall()
            ]
    finally:
        conn.close()

    query_lower = (query or "").lower()
    for costume_name, asset_tag in items:
        if costume_name and costume_name.lower() in query_lower:
            return costume_name
        if asset_tag and asset_tag.lower() in query_lower:
            return costume_name

    return None
