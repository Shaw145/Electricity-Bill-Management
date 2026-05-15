"""
SQLite connection singleton.
All modules should call get_connection() instead of creating their own.
"""
import os
import sqlite3
from typing import Optional

# Resolve DB path from project root
_BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(_BASE, "data", "electricity.db")

_connection: Optional[sqlite3.Connection] = None


def _apply_migrations(conn: sqlite3.Connection) -> None:
    """Apply any schema migrations needed for existing databases."""
    # Migration: add upi_id column to payments if it doesn't exist yet
    pay_cols = [row[1] for row in conn.execute("PRAGMA table_info(payments)").fetchall()]
    if "upi_id" not in pay_cols:
        conn.execute("ALTER TABLE payments ADD COLUMN upi_id TEXT")
        conn.commit()

    # Migration: add pincode column to customers if it doesn't exist yet
    cust_cols = [row[1] for row in conn.execute("PRAGMA table_info(customers)").fetchall()]
    if "pincode" not in cust_cols:
        conn.execute("ALTER TABLE customers ADD COLUMN pincode TEXT")
        conn.commit()


def get_connection() -> sqlite3.Connection:
    """Return (and lazily create) the shared SQLite connection."""
    global _connection
    if _connection is None:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        _connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        _connection.execute("PRAGMA foreign_keys = ON")
        _connection.execute("PRAGMA journal_mode = WAL")
        _apply_migrations(_connection)
    return _connection


def close_connection():
    """Close the shared connection (call on application exit)."""
    global _connection
    if _connection:
        _connection.close()
        _connection = None
