"""Read-side helpers for the local API, backed by the committed data files.

Paths are module attributes read at call time so tests can point them at temp files.
"""

import json

from app.config import GMP_HISTORY_PATH, HISTORY_DIR, SNAPSHOT_PATH
from app.models import Snapshot


def load_snapshot() -> Snapshot | None:
    if not SNAPSHOT_PATH.exists():
        return None
    return Snapshot.model_validate_json(SNAPSHOT_PATH.read_text(encoding="utf-8"))


def _history_files(newest_first: bool = False):
    return sorted(HISTORY_DIR.glob("*.json"), reverse=newest_first)


def list_history() -> list[dict]:
    """Summaries of stored snapshots, newest first."""
    items = []
    for file in _history_files(newest_first=True):
        data = json.loads(file.read_text(encoding="utf-8"))
        items.append(
            {"file": file.name, "generated_at": data.get("generated_at"), "ipo_count": len(data.get("ipos", []))}
        )
    return items


def ipo_history(ipo_id: str) -> list[dict]:
    """The IPO's record in each snapshot where it appears, oldest first."""
    entries = []
    for file in _history_files():
        data = json.loads(file.read_text(encoding="utf-8"))
        for ipo in data.get("ipos", []):
            if ipo.get("id") == ipo_id:
                entries.append({"collected_at": data.get("generated_at"), "ipo": ipo})
                break
    return entries


def gmp_history(ipo_id: str) -> list[dict]:
    if not GMP_HISTORY_PATH.exists():
        return []
    lines = GMP_HISTORY_PATH.read_text(encoding="utf-8").splitlines()
    rows = (json.loads(line) for line in lines if line.strip())
    return [row for row in rows if row.get("ipo_id") == ipo_id]
