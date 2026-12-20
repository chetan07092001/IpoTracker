from app import collector, db
from app.sources import gmp_feed, ipo_feed


def test_rebuild_from_history(tmp_path, monkeypatch, ipo_payload, gmp_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    monkeypatch.setattr(gmp_feed, "fetch", lambda: gmp_payload)
    history_dir = tmp_path / "history"
    gmp_path = tmp_path / "gmp_history.ndjson"
    collector.run(tmp_path / "ipos.json", history_dir, gmp_path)

    counts = db.rebuild(tmp_path / "test.db", history_dir, gmp_path)
    assert counts == {"snapshots": 1, "ipos": len(ipo_payload["issues"]), "gmp_rows": 1}

    conn = db.connect(tmp_path / "test.db")
    row = conn.execute("SELECT * FROM ipo_master WHERE id = 'supreetchemicals'").fetchone()
    assert row["ipo_name"] == "Supreet Chemicals Limited"
    assert row["price_band_max"] == 142
    gmp = conn.execute("SELECT gmp_value FROM gmp_history WHERE ipo_id = 'supreetchemicals'").fetchone()
    assert gmp["gmp_value"] == 10
    conn.close()

    # Rebuilding is idempotent.
    assert db.rebuild(tmp_path / "test.db", history_dir, gmp_path) == counts
