"""
main.py — Application entry point.
Run with:  python main.py
"""
import os
import sys

# Force UTF-8 output on Windows terminals
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.db.init_db import init_db
from src.db.seed import seed_data
from src.services.auth_service import AuthService
from src.cli.menu import main_menu

if __name__ == "__main__":
    init_db()       # Create tables if not exist
    seed_data()     # Insert sample data (idempotent)

    auth = AuthService()
    try:
        main_menu(auth)
    except KeyboardInterrupt:
        print("\n\n  Interrupted. Goodbye!\n")
    finally:
        from src.db.connection import close_connection
        close_connection()
