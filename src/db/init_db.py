"""
Initialize the database: create tables from schema.sql.
Run directly:  python -m src.db.init_db
"""
import os
from src.db.connection import get_connection

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def init_db():
    conn = get_connection()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = f.read()
    conn.executescript(schema)
    conn.commit()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
