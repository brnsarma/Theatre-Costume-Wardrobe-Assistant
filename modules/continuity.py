from modules.database import get_connection

def verify_continuity(actor):

    conn = get_connection()

    query = """

    SELECT

        scene_name,

        costume_name

    FROM assignments

    JOIN performers USING(performer_id)

    JOIN costumes USING(costume_id)

    JOIN scenes USING(scene_id)

    WHERE performer_name=?

    ORDER BY scene_id

    """

    rows = conn.execute(
        query,
        (actor,)
    ).fetchall()

    conn.close()

    return rows