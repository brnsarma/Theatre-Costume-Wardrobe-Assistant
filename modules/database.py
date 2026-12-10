"""
Database access helpers (SQLite).

The database path is absolute, so the app and the tests work regardless of
the directory they are launched from. It can be overridden with the
DATABASE_PATH environment variable (see .env.example).
"""

import os
"""SQLite connection and schema introspection helpers."""

from pathlib import Path
import sqlite3
from contextlib import contextmanager

from modules.logger import get_logger

logger = get_logger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_DEFAULT_DB = os.path.join("database", "wardrobe.db")

_configured_path = os.getenv("DATABASE_PATH", _DEFAULT_DB)

DB_PATH = (
    _configured_path
    if os.path.isabs(_configured_path)
    else os.path.join(BASE_DIR, _configured_path)
)


def get_connection():
    """Open a new SQLite connection (caller is responsible for closing it)."""
    logger.debug("Opening database connection: %s", DB_PATH)
    return sqlite3.connect(DB_PATH)


@contextmanager
def db_connection(commit=False):
    """
    Context manager that always closes the connection.

    with db_connection() as conn:               # read-only usage
        conn.execute(...)

    with db_connection(commit=True) as conn:    # write usage
        conn.execute("INSERT ...")              # commits on success,
                                                # rolls back on error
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
