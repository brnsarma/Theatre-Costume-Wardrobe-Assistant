import sqlite3


def extract_actor(query):

    conn = sqlite3.connect(
        "database/wardrobe.db"
    )

    actors = conn.execute(
        """
        SELECT performer_name
        FROM performers
        """
    ).fetchall()

    conn.close()

    query = query.lower()

    for actor in actors:

        actor_name = actor[0]

        if actor_name.lower() in query:

            return actor_name

    return None


def extract_costume(query):

    conn = sqlite3.connect(
        "database/wardrobe.db"
    )

    costumes = conn.execute(
        """
        SELECT costume_name
        FROM costumes
        """
    ).fetchall()

    conn.close()

    query = query.lower()

    for item in costumes:

        costume_name = item[0]

        if costume_name.lower() in query:

            return costume_name

    return None