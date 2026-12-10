"""Database queries and audit logging for costume inventory."""

from datetime import date

from modules.database import get_connection, table_exists

STATUS_ACTION_MAP = {
    "Available": "Check-In",
    "In Use": "Check-Out",
    "Missing": "Marked Missing",
    "Repair": "Repair Sent",
    "Retired": "Audit",
}


def get_missing_costumes() -> list[tuple[str, str]]:
    """Return (costume_name, storage_location) for all costumes marked Missing."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT costume_name, storage_location
            FROM costumes
            WHERE status = 'Missing'
            ORDER BY costume_name COLLATE NOCASE
            """
        ).fetchall()
    finally:
        conn.close()


def get_costumes_by_status(status: str) -> list[tuple[str, str, str]]:
    """Return (costume_name, storage_location, asset_tag) for a given status."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT costume_name, storage_location, asset_tag
            FROM costumes
            WHERE status = ? COLLATE NOCASE
            ORDER BY costume_name COLLATE NOCASE
            """,
            (status.strip(),),
        ).fetchall()
    finally:
        conn.close()


def get_inventory_items(
    status: str | None = None,
    condition_grade: str | None = None,
) -> list[dict]:
    """Return full inventory records optionally filtered by status and condition."""
    conn = get_connection()
    try:
        clauses: list[str] = []
        params: list[str] = []
        if status and status != "All":
            clauses.append("status = ?")
            params.append(status)
        if condition_grade and condition_grade != "All":
            clauses.append("condition_grade = ?")
            params.append(condition_grade)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = conn.execute(
            f"""
            SELECT
                costume_id,
                asset_tag,
                costume_name,
                category,
                size,
                color,
                condition_grade,
                status,
                storage_location,
                estimated_value
            FROM costumes
            {where_sql}
            ORDER BY costume_id
            """,
            params,
        ).fetchall()

        return [
            {
                "costume_id": row[0],
                "asset_tag": row[1],
                "costume_name": row[2],
                "category": row[3],
                "size": row[4],
                "color": row[5],
                "condition_grade": row[6],
                "status": row[7],
                "storage_location": row[8],
                "estimated_value": row[9],
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_inventory_logs(costume_id: int | None = None, limit: int = 50) -> list[dict]:
    """Return recent inventory_log audit entries joined with costume metadata."""
    conn = get_connection()
    try:
        if not table_exists(conn, "inventory_log"):
            return []

        where_sql = "WHERE l.costume_id = ?" if costume_id is not None else ""
        params: tuple = (costume_id, limit) if costume_id is not None else (limit,)
        rows = conn.execute(
            f"""
            SELECT
                l.log_id,
                c.asset_tag,
                c.costume_name,
                l.action_type,
                COALESCE(l.previous_status, '') AS previous_status,
                COALESCE(l.new_status, '') AS new_status,
                l.action_date,
                l.performed_by,
                COALESCE(l.notes, '') AS notes
            FROM inventory_log AS l
            JOIN costumes AS c ON c.costume_id = l.costume_id
            {where_sql}
            ORDER BY l.action_date DESC, l.log_id DESC
            LIMIT ?
            """,
            params,
        ).fetchall()

        return [
            {
                "log_id": row[0],
                "asset_tag": row[1],
                "costume_name": row[2],
                "action_type": row[3],
                "previous_status": row[4],
                "new_status": row[5],
                "action_date": row[6],
                "performed_by": row[7],
                "notes": row[8],
            }
            for row in rows
        ]
    finally:
        conn.close()


def update_costume_status(
    costume_id: int,
    new_status: str,
    performed_by: str = "Wardrobe Manager",
    notes: str = "",
    action_type: str | None = None,
) -> tuple[str, str]:
    """Update a costume's status and append an audit row to inventory_log."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT costume_name, status FROM costumes WHERE costume_id = ?",
            (costume_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"Costume id {costume_id} not found")

        costume_name, prev_status = row
        resolved_action = action_type or STATUS_ACTION_MAP.get(new_status, "Audit")
        if prev_status == "Repair" and new_status == "Available":
            resolved_action = "Repair Completed"
        elif prev_status == "Missing" and new_status == "Available":
            resolved_action = "Found"

        conn.execute(
            "UPDATE costumes SET status = ? WHERE costume_id = ?",
            (new_status, costume_id),
        )
        conn.execute(
            """
            INSERT INTO inventory_log (
                costume_id, action_type, previous_status, new_status,
                action_date, performed_by, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                costume_id,
                resolved_action,
                prev_status,
                new_status,
                date.today().isoformat(),
                performed_by.strip() or "Wardrobe Manager",
                notes.strip() or f"Status updated from {prev_status} to {new_status}",
            ),
        )
        conn.commit()
        return prev_status, costume_name
    finally:
        conn.close()
