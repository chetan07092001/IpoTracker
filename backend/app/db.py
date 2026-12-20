"""Local SQLite database, rebuilt from the committed history files. Never committed itself."""

import json
import sqlite3
from pathlib import Path

from app.config import DB_PATH, GMP_HISTORY_PATH, HISTORY_DIR

SCHEMA = """
CREATE TABLE ipo_snapshots (
    id INTEGER PRIMARY KEY,
    collected_at TEXT NOT NULL UNIQUE,
    payload_json TEXT NOT NULL
);
CREATE TABLE ipo_master (
    id TEXT PRIMARY KEY,
    ipo_name TEXT NOT NULL,
    symbol TEXT,
    category TEXT,
    exchange TEXT,
    open_date TEXT,
    close_date TEXT,
    listing_date TEXT,
    price_band_min REAL,
    price_band_max REAL,
    lot_size INTEGER,
    issue_size TEXT,
    last_seen_at TEXT NOT NULL
);
CREATE TABLE gmp_history (
    id INTEGER PRIMARY KEY,
    ipo_id TEXT NOT NULL,
    gmp_value REAL NOT NULL,
    gmp_percentage REAL,
    source TEXT NOT NULL,
    source_updated_at TEXT NOT NULL,
    collected_at TEXT NOT NULL
);
CREATE INDEX idx_gmp_history_ipo ON gmp_history (ipo_id, collected_at);
"""


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def rebuild(
    db_path: Path = DB_PATH,
    history_dir: Path = HISTORY_DIR,
    gmp_history_path: Path = GMP_HISTORY_PATH,
) -> dict[str, int]:
    """Recreate the database from scratch. Later snapshots overwrite earlier ipo_master rows."""
    db_path.unlink(missing_ok=True)
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        snapshots = 0
        for file in sorted(history_dir.glob("*.json")):
            body = file.read_text(encoding="utf-8")
            snapshot = json.loads(body)
            collected_at = snapshot["generated_at"]
            conn.execute(
                "INSERT OR REPLACE INTO ipo_snapshots (collected_at, payload_json) VALUES (?, ?)",
                (collected_at, body),
            )
            conn.executemany(
                """INSERT OR REPLACE INTO ipo_master VALUES
                   (:id, :name, :symbol, :category, :exchange, :open_date, :close_date,
                    :listing_date, :price_band_min, :price_band_max, :lot_size, :issue_size, :seen)""",
                [
                    {**ipo, "exchange": ",".join(ipo.get("exchanges") or []), "seen": collected_at}
                    for ipo in snapshot.get("ipos", [])
                ],
            )
            snapshots += 1

        gmp_rows = 0
        if gmp_history_path.exists():
            for line in gmp_history_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                conn.execute(
                    """INSERT INTO gmp_history
                       (ipo_id, gmp_value, gmp_percentage, source, source_updated_at, collected_at)
                       VALUES (:ipo_id, :gmp_value, :gmp_percentage, :source, :source_updated_at,
                               :collected_at)""",
                    row,
                )
                gmp_rows += 1
        conn.commit()
        masters = conn.execute("SELECT COUNT(*) FROM ipo_master").fetchone()[0]
    finally:
        conn.close()
    return {"snapshots": snapshots, "ipos": masters, "gmp_rows": gmp_rows}
