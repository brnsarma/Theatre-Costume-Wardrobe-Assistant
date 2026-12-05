from modules.database import get_connection

def get_assignment(actor_name):

    conn = get_connection()

    query = """
    SELECT

        p.performer_name,

        c.costume_name,

        s.scene_name

    FROM assignments a

    JOIN performers p

    ON p.performer_id=a.performer_id

    JOIN costumes c

    ON c.costume_id=a.costume_id

    JOIN scenes s

    ON s.scene_id=a.scene_id

    WHERE p.performer_name=?
    """

    rows = conn.execute(
        query,
        (actor_name,)
    ).fetchall()

    conn.close()

    return rows