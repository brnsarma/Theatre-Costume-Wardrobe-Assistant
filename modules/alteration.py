from modules.database import get_connection

def get_alterations(costume):

    conn = get_connection()

    query = """
    SELECT

        alteration_date,

        tailor_name,

        alteration_type,

        remarks

    FROM alterations

    JOIN costumes

    USING(costume_id)

    WHERE costume_name=?
    """

    rows = conn.execute(
        query,
        (costume,)
    ).fetchall()

    conn.close()

    return rows