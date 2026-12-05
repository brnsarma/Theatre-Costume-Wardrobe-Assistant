from modules.database import get_connection

def get_missing_costumes():

    conn = get_connection()

    query = """
    SELECT costume_name,
           storage_location

    FROM costumes

    WHERE status='Missing'
    """

    rows = conn.execute(query).fetchall()

    conn.close()

    return rows