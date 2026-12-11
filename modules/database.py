import os
import sqlite3
from contextlib import contextmanager

# Safely locate the database file regardless of where the script is run from
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")


def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    # SQLite leaves foreign keys off by default; the schema relies on them
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_connection(commit=False):
    """
    Context manager that always closes the connection.

    with db_connection() as conn:               # read-only usage
        conn.execute(...)

    with db_connection(commit=True) as conn:    # write usage: commits on
        conn.execute("INSERT ...")              # success, rolls back on error
    """
    conn = get_connection()
    try:
        yield conn
        if commit:
            conn.commit()
    except Exception:
        if commit:
            conn.rollback()
        raise
    finally:
        conn.close()


def table_exists(conn, table_name: str) -> bool:
    """Check if a specific table exists in the SQLite database."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?;", 
        (table_name,)
    )
    return cursor.fetchone() is not None


def get_table_columns(conn, table_name: str) -> list[str]:
    """Retrieve a list of column names for a given table."""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    # The PRAGMA command returns rows where the second item (index 1) is the column name
    return [row[1] for row in cursor.fetchall()]