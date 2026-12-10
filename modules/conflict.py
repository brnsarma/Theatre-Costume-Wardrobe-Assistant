"""Double-booking conflict detection queries."""

from modules.database import get_connection, get_table_columns


def detect_conflicts() -> list[tuple[int, int, int]]:
    """Return (costume_id, scene_id, count) for active costumes assigned >1 time in a scene."""
    conn = get_connection()
    try:
        assign_cols = get_table_columns(conn, "assignments")
        where_sql = (
            "WHERE COALESCE(assignment_status, 'Assigned') != 'Cancelled'"
            if "assignment_status" in assign_cols
            else ""
        )
        return conn.execute(
            f"""
            SELECT
                costume_id,
                scene_id,
                COUNT(*)
            FROM assignments
            {where_sql}
            GROUP BY costume_id, scene_id
            HAVING COUNT(*) > 1
            """
        ).fetchall()
    finally:
        conn.close()


def detect_detailed_conflicts() -> list[dict]:
    """Return conflict rows enriched with costume name, asset tag, scene name, and performers."""
    conn = get_connection()
    try:
        assign_cols = get_table_columns(conn, "assignments")
        costume_cols = get_table_columns(conn, "costumes")
        scene_cols = get_table_columns(conn, "scenes")

        where_sql = (
            "WHERE COALESCE(a.assignment_status, 'Assigned') != 'Cancelled'"
            if "assignment_status" in assign_cols
            else ""
        )
        asset_expr = "c.asset_tag" if "asset_tag" in costume_cols else "''"
        order_col = "s.scene_order" if "scene_order" in scene_cols else "s.scene_id"

        rows = conn.execute(
            f"""
            SELECT
                c.costume_id,
                {asset_expr} AS asset_tag,
                c.costume_name,
                s.scene_id,
                s.scene_name,
                COUNT(*) AS conflict_count,
                GROUP_CONCAT(p.performer_name, ', ') AS performers
            FROM assignments AS a
            JOIN costumes AS c ON a.costume_id = c.costume_id
            JOIN scenes AS s ON a.scene_id = s.scene_id
            JOIN performers AS p ON a.performer_id = p.performer_id
            {where_sql}
            GROUP BY a.costume_id, a.scene_id
            HAVING COUNT(*) > 1
            ORDER BY {order_col}, c.costume_name COLLATE NOCASE
            """
        ).fetchall()

        return [
            {
                "costume_id": row[0],
                "asset_tag": row[1],
                "costume_name": row[2],
                "scene_id": row[3],
                "scene_name": row[4],
                "conflict_count": row[5],
                "performers": row[6],
            }
            for row in rows
        ]
    finally:
        conn.close()
