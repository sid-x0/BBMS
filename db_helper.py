"""
Database helper module - SQLite connection (stdlib, no MySQL required).
"""

import sqlite3
from config import DATABASE_PATH


def get_db_connection():
    """Create SQLite connection; rows accessible as dict-like sqlite3.Row."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _row_to_dict(row):
    if row is None:
        return None
    return dict(row)


def execute_query(sql, params=None, fetch_one=False):
    """Run SELECT and return list of dicts (or single dict)."""
    conn = get_db_connection()
    try:
        cur = conn.execute(sql, params or ())
        if fetch_one:
            return _row_to_dict(cur.fetchone())
        return [_row_to_dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def execute_write(sql, params=None):
    """Run INSERT/UPDATE/DELETE; return last row id."""
    conn = get_db_connection()
    try:
        cur = conn.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
