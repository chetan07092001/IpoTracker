import pytest
from fastapi.testclient import TestClient

from app import collector, main
from app.services import ipo_service
from app.sources import gmp_feed, ipo_feed


@pytest.fixture
def client(tmp_path, monkeypatch, ipo_payload, gmp_payload):
    monkeypatch.setattr(ipo_feed, "fetch", lambda: ipo_payload)
    monkeypatch.setattr(gmp_feed, "fetch", lambda: gmp_payload)
    snapshot, history_dir, gmp_path = tmp_path / "ipos.json", tmp_path / "history", tmp_path / "gmp.ndjson"
    collector.run(snapshot, history_dir, gmp_path)

    monkeypatch.setattr(ipo_service, "SNAPSHOT_PATH", snapshot)
    monkeypatch.setattr(ipo_service, "HISTORY_DIR", history_dir)
    monkeypatch.setattr(ipo_service, "GMP_HISTORY_PATH", gmp_path)
    return TestClient(main.app)


def test_health():
    response = TestClient(main.app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ipos(client, ipo_payload):
    data = client.get("/api/ipos").json()
    assert data["schema_version"] == 1
    assert len(data["ipos"]) == len(ipo_payload["issues"])


def test_ipo_detail_and_404(client):
    assert client.get("/api/ipos/supreetchemicals").json()["symbol"] == "SUPREET"
    assert client.get("/api/ipos/does-not-exist").status_code == 404


def test_history_endpoints(client):
    assert len(client.get("/api/history").json()) == 1
    assert len(client.get("/api/ipos/supreetchemicals/history").json()) == 1
    gmp = client.get("/api/ipos/supreetchemicals/gmp-history").json()
    assert [row["gmp_value"] for row in gmp] == [10.0]
