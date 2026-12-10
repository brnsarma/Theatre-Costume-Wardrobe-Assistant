"""Single-costume status lookup helpers."""

from modules.database import get_connection, get_table_columns


def get_costume_status(costume_name: str) -> tuple[str, str, str] | None:
    """Return (costume_name, status, storage_location) for a costume name."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT
                costume_name,
                status,
                storage_location
            FROM costumes
            WHERE costume_name = ? COLLATE NOCASE
            """,
            ((costume_name or "").strip(),),
        ).fetchone()
    finally:
        conn.close()


def get_costume_details(costume_name: str) -> dict | None:
    """Return full status and metadata for a single costume."""
    conn = get_connection()
    try:
        cols = get_table_columns(conn, "costumes")
        asset_expr = "asset_tag" if "asset_tag" in cols else "NULL"
        cond_expr = "condition_grade" if "condition_grade" in cols else "'Good'"
        size_expr = "size" if "size" in cols else "NULL"

        row = conn.execute(
            f"""
            SELECT
                costume_name,
                {asset_expr} AS asset_tag,
                status,
                {cond_expr} AS condition_grade,
                {size_expr} AS size,
                storage_location
            FROM costumes
            WHERE costume_name = ? COLLATE NOCASE
            """,
            ((costume_name or "").strip(),),
        ).fetchone()

        if row is None:
            return None

        return {
            "costume_name": row[0],
            "asset_tag": row[1],
            "status": row[2],
            "condition_grade": row[3],
            "size": row[4],
            "storage_location": row[5],
        }
    finally:
        conn.close()
