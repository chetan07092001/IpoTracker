"""Collect IPO data from public sources and write the validated snapshot to data/ipos.json.

Usage (from backend/):  python -m app.collector

Exit code is 1 if the IPO source failed or was rejected; the previous valid IPO records are
kept in that case and the failure is recorded in `source_health`. A GMP source failure is
recorded but does not change the exit code, and previously sourced GMP values are kept.
"""

import json
import logging
import os
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

from pydantic import ValidationError

from app import history, normalizer
from app.config import GMP_HISTORY_PATH, HISTORY_DIR, IST, SCHEMA_VERSION, SNAPSHOT_PATH
from app.matching import match_gmp
from app.models import Ipo, Snapshot, SourceHealth
from app.services import gmp_service
from app.sources import gmp_feed, ipo_feed
from app.sources.base import SourceError
from app.validation import check_ipo_batch

log = logging.getLogger("collector")


def now_ist() -> str:
    return datetime.now(IST).isoformat(timespec="seconds")


def load_snapshot(path: Path = SNAPSHOT_PATH) -> Snapshot | None:
    if not path.exists():
        return None
    try:
        return Snapshot.model_validate_json(path.read_text(encoding="utf-8"))
    except (ValidationError, OSError) as exc:
        log.error("Existing snapshot at %s is unreadable (%s); treating as absent", path, exc)
        return None


def write_snapshot(snapshot: Snapshot, path: Path = SNAPSHOT_PATH) -> None:
    """Write atomically so a crash never leaves a half-written snapshot."""
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(snapshot.model_dump(mode="json"), ensure_ascii=False, indent=1)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".ipos-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(body + "\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def collect_ipos(previous: Snapshot | None, health: SourceHealth) -> list[Ipo] | None:
    """Fetch, validate and normalize IPO records. Returns None if the batch must be rejected."""
    health.last_attempt = now_ist()
    try:
        result = ipo_feed.parse(ipo_feed.fetch())
    except SourceError as exc:
        health.last_error = str(exc)
        log.error("%s", exc)
        return None

    ipos = normalizer.normalize_issues(result.issues)
    problems = check_ipo_batch(
        ipos,
        invalid_count=len(result.invalid),
        declared_count=result.declared_count,
        previous_count=len(previous.ipos) if previous else None,
    )
    if problems:
        health.last_error = "rejected: " + "; ".join(problems)
        log.error("IPO batch rejected: %s", "; ".join(problems))
        return None

    health.last_success = health.last_attempt
    health.last_error = None
    health.source_updated_at = result.source_updated_at
    health.record_count = len(ipos)
    log.info("IPO feed: %d records accepted (%d invalid skipped)", len(ipos), len(result.invalid))
    return ipos


def collect_gmp(
    ipos: list[Ipo], previous: Snapshot | None, health: SourceHealth
) -> tuple[list[Ipo], set[str]]:
    """Attach GMP to IPOs. A GMP failure never blocks IPO updates and never erases valid GMP.

    Returns the updated IPOs and the ids that received freshly sourced GMP this run.
    """
    health.last_attempt = now_ist()
    matched_ids: set[str] = set()
    try:
        result = gmp_feed.parse(gmp_feed.fetch())
    except SourceError as exc:
        health.last_error = str(exc)
        log.warning("%s", exc)
    else:
        matches, unmatched = match_gmp(ipos, result.entries)
        ipos = gmp_service.apply_gmp(ipos, matches, result.updated_at)
        matched_ids = set(matches)
        health.last_success = health.last_attempt
        health.last_error = None
        health.source_updated_at = result.updated_at
        health.record_count = len(result.entries)
        parts = [result.note, f"{len(matches)} matched", f"{len(unmatched)} unmatched"]
        health.note = "; ".join(p for p in parts if p)
        log.info("GMP feed: %s", health.note)

    if previous:
        ipos = gmp_service.carry_forward(ipos, previous.ipos, datetime.now(IST).date(), matched_ids)
    return ipos, matched_ids


def run(
    snapshot_path: Path = SNAPSHOT_PATH,
    history_dir: Path = HISTORY_DIR,
    gmp_history_path: Path = GMP_HISTORY_PATH,
) -> bool:
    previous = load_snapshot(snapshot_path)
    health = dict(previous.source_health) if previous else {}
    ipo_health = health.setdefault(ipo_feed.SOURCE_KEY, SourceHealth())
    gmp_health = health.setdefault(gmp_feed.SOURCE_KEY, SourceHealth())

    ipos = collect_ipos(previous, ipo_health)
    ok = ipos is not None
    if not ok:
        ipos = previous.ipos if previous else []

    ipos, gmp_matched_ids = collect_gmp(ipos, previous, gmp_health)

    snapshot = Snapshot(
        schema_version=SCHEMA_VERSION,
        generated_at=now_ist(),
        attribution=[ipo_feed.ATTRIBUTION, gmp_feed.ATTRIBUTION],
        source_health=health,
        ipos=sorted(ipos, key=lambda i: i.open_date or date.min, reverse=True),
    )
    write_snapshot(snapshot, snapshot_path)
    log.info("Wrote %s (%d IPOs)", snapshot_path, len(snapshot.ipos))

    if snapshot.ipos:
        history.write_history_snapshot(snapshot, history_dir)
        history.append_gmp_history(snapshot, gmp_matched_ids, gmp_history_path)
    return ok


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    return 0 if run() else 1


if __name__ == "__main__":
    sys.exit(main())
