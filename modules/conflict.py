from modules.database import get_connection

def detect_conflicts():

    conn = get_connection()

    query = """

    SELECT

        costume_id,

        scene_id,

        COUNT(*)

    FROM assignments

    GROUP BY

        costume_id,

        scene_id

    HAVING COUNT(*) > 1

    """

    rows = conn.execute(query).fetchall()

    conn.close()

    return rows