import json
from datetime import datetime, timedelta

import pytest

from app import collector
from app.sources import gmp_feed, ipo_feed
from app.sources.base import SourceError


@pytest.fixture(autouse=True)
def stub_gmp(monkeypatch, gmp_payload):
    monkeypatch.setattr(gmp_feed, "fetch", lambda: gmp_payload)


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_collector(path):
    """Run with every output file under the test's temp directory."""
    return collector.run(path, path.parent / "history", path.parent / "gmp_history.ndjson")


def _history(path):
    return sorted((path.parent / "history").glob("*.json"))


def _gmp_rows(path):
    gmp_file = path.parent / "gmp_history.ndjson"
    if not gmp_file.exists():
        return []
    return [json.loads(line) for line in gmp_file.read_text(encoding="utf-8").splitlines()]


def test_history_written_once_per_change(tmp_path, monkeypatch, ipo_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    path = tmp_path / "ipos.json"
    run_collector(path)
    assert len(_history(path)) == 1
    assert len(_gmp_rows(path)) == 1  # Supreet

    # Same data again: no new history file, no duplicate GMP row.
    run_collector(path)
    assert len(_history(path)) == 1
    assert len(_gmp_rows(path)) == 1


def test_history_written_when_data_changes(tmp_path, monkeypatch, ipo_payload, gmp_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    path = tmp_path / "ipos.json"
    run_collector(path)
    # History files are named by minute; move the first aside so the second run gets its own name.
    for old in _history(path):
        old.rename(old.with_name("2000-01-01-0000.json"))

    newer = datetime.fromisoformat(gmp_payload["updated_at"]) + timedelta(hours=1)
    gmp_payload["updated_at"] = newer.isoformat()
    supreet = next(e for e in gmp_payload["ipos"] if e["slug"] == "supreet-chemicals-ltd")
    supreet["gmp_median"] = 12.0
    run_collector(path)

    assert len(_history(path)) == 2
    rows = _gmp_rows(path)
    assert [r["gmp_value"] for r in rows] == [10.0, 12.0]
    assert all(r["ipo_id"] == "supreetchemicals" for r in rows)


def test_successful_run_writes_snapshot(tmp_path, monkeypatch, ipo_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    path = tmp_path / "ipos.json"

    assert run_collector(path) is True
    data = _read(path)
    assert data["schema_version"] == 1
    assert len(data["ipos"]) == len(ipo_payload["issues"])
    health = data["source_health"]["ipo_feed"]
    assert health["last_success"] and health["last_error"] is None
    assert "status" not in data["ipos"][0]  # status is derived client-side


def test_source_failure_keeps_previous_records(tmp_path, monkeypatch, ipo_payload):
    path = tmp_path / "ipos.json"
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    run_collector(path)
    before = _read(path)

    def boom():
        raise SourceError("ipo_feed: HTTP 503")

    monkeypatch.setattr(ipo_feed, "fetch", boom)
    assert run_collector(path) is False

    after = _read(path)
    assert after["ipos"] == before["ipos"]
    health = after["source_health"]["ipo_feed"]
    assert health["last_error"] == "ipo_feed: HTTP 503"
    assert health["last_success"] == before["source_health"]["ipo_feed"]["last_success"]


def test_rejected_batch_keeps_previous_records(tmp_path, monkeypatch, ipo_payload):
    path = tmp_path / "ipos.json"
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    run_collector(path)
    before = _read(path)

    shrunk = dict(ipo_payload, issues=ipo_payload["issues"][:2])
    shrunk["meta"] = dict(ipo_payload["meta"], count={"issues": 2})
    monkeypatch.setattr(ipo_feed, "fetch", lambda: shrunk)
    assert run_collector(path) is False

    after = _read(path)
    assert after["ipos"] == before["ipos"]
    assert after["source_health"]["ipo_feed"]["last_error"].startswith("rejected:")


def test_first_run_failure_writes_empty_snapshot(tmp_path, monkeypatch):
    def boom():
        raise SourceError("ipo_feed: timeout")

    monkeypatch.setattr(ipo_feed, "fetch", boom)
    path = tmp_path / "ipos.json"
    assert run_collector(path) is False
    assert _read(path)["ipos"] == []


def test_gmp_is_attached_and_attributed(tmp_path, monkeypatch, ipo_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    path = tmp_path / "ipos.json"
    run_collector(path)
    data = _read(path)

    supreet = next(i for i in data["ipos"] if i["id"] == "supreetchemicals")
    assert supreet["gmp"]["value"] == 10.0
    assert supreet["gmp"]["base_price"] == 142.0
    assert supreet["gmp"]["source"] == "gmptoday.in"
    others = [i for i in data["ipos"] if i["id"] != "supreetchemicals"]
    assert all(i["gmp"] is None for i in others)
    assert "1 matched" in data["source_health"]["gmp_feed"]["note"]
    assert any("gmptoday.in" in a for a in data["attribution"])


def test_gmp_failure_keeps_ipo_update_and_previous_gmp(tmp_path, monkeypatch, ipo_payload):
    # Carry-forward only applies before listing; keep the test independent of today's date.
    supreet_raw = next(i for i in ipo_payload["issues"] if i["id"] == "supreetchemicals")
    supreet_raw["dates"]["listing"] = "2099-01-01"
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    path = tmp_path / "ipos.json"
    run_collector(path)
    before = next(i for i in _read(path)["ipos"] if i["id"] == "supreetchemicals")

    def boom():
        raise SourceError("gmp_feed: HTTP 500")

    monkeypatch.setattr(gmp_feed, "fetch", boom)
    assert run_collector(path) is True  # GMP failure does not fail the run

    data = _read(path)
    after = next(i for i in data["ipos"] if i["id"] == "supreetchemicals")
    assert after["gmp"] == before["gmp"]
    assert data["source_health"]["gmp_feed"]["last_error"] == "gmp_feed: HTTP 500"
    assert data["source_health"]["ipo_feed"]["last_error"] is None
