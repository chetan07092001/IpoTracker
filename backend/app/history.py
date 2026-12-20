"""Append-only history files that are committed to Git (the production source of truth).

- data/history/YYYY-MM-DD-HHMM.json : full snapshot, written only when IPO/GMP data changed
- data/gmp_history.ndjson           : one line per IPO per new GMP observation
"""

import json
import logging
from datetime import datetime
from pathlib import Path

from app.config import GMP_HISTORY_PATH, HISTORY_DIR
from app.models import Snapshot

log = logging.getLogger(__name__)


def _ipos_payload(snapshot: Snapshot) -> list[dict]:
    return [ipo.model_dump(mode="json") for ipo in snapshot.ipos]


def latest_history_file(history_dir: Path = HISTORY_DIR) -> Path | None:
    files = sorted(history_dir.glob("*.json"))
    return files[-1] if files else None


def write_history_snapshot(snapshot: Snapshot, history_dir: Path = HISTORY_DIR) -> Path | None:
    """Write a dated snapshot if its IPO data differs from the most recent one."""
    payload = _ipos_payload(snapshot)
    latest = latest_history_file(history_dir)
    if latest is not None:
        try:
            if json.loads(latest.read_text(encoding="utf-8")).get("ipos") == payload:
                log.info("History unchanged since %s; not writing a new file", latest.name)
                return None
        except (OSError, json.JSONDecodeError) as exc:
            log.warning("Could not read %s (%s); writing a new history file", latest, exc)

    history_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.fromisoformat(snapshot.generated_at).strftime("%Y-%m-%d-%H%M")
    path = history_dir / f"{stamp}.json"
    body = json.dumps(snapshot.model_dump(mode="json"), ensure_ascii=False, separators=(",", ":"))
    path.write_text(body + "\n", encoding="utf-8", newline="\n")
    log.info("Wrote history snapshot %s", path.name)
    return path


def _recorded_gmp_keys(path: Path) -> set[tuple[str, str]]:
    keys: set[tuple[str, str]] = set()
    if not path.exists():
        return keys
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
            keys.add((row["ipo_id"], row["source_updated_at"]))
        except (json.JSONDecodeError, KeyError):
            continue
    return keys


def append_gmp_history(
    snapshot: Snapshot, matched_ids: set[str], path: Path = GMP_HISTORY_PATH
) -> int:
    """Append GMP observations freshly sourced this run. Carried-forward values are not re-recorded."""
    recorded = _recorded_gmp_keys(path)
    lines = []
    for ipo in snapshot.ipos:
        gmp = ipo.gmp
        if ipo.id not in matched_ids or gmp is None or (ipo.id, gmp.updated_at) in recorded:
            continue
        row = {
            "ipo_id": ipo.id,
            "name": ipo.name,
            "gmp_value": gmp.value,
            "gmp_min": gmp.min,
            "gmp_max": gmp.max,
            "gmp_percentage": gmp.percent,
            "base_price": gmp.base_price,
            "subscription": ipo.subscription,
            "source": gmp.source,
            "source_updated_at": gmp.updated_at,
            "collected_at": snapshot.generated_at,
        }
        lines.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")))

    if lines:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
        log.info("Appended %d GMP history rows", len(lines))
    return len(lines)
