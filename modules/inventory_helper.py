from modules.database import get_connection


def get_costume_status(costume_name):

    conn = get_connection()

    query = """
    SELECT
        costume_name,
        status,
        storage_location
    FROM costumes
    WHERE costume_name=?
    """

    row = conn.execute(
        query,
        (costume_name,)
    ).fetchone()

    conn.close()

    return row
