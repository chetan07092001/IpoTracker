"""Rebuild the local SQLite database from data/history and data/gmp_history.ndjson.

Usage (from backend/):  python -m scripts.rebuild_db
"""

from app import db

if __name__ == "__main__":
    counts = db.rebuild()
    print(f"Rebuilt {db.DB_PATH}: {counts}")
