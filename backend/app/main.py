"""Local-only FastAPI backend for debugging and analysis. Not deployed.

Search, filtering and status are computed in the React app (same as production), so these
endpoints simply expose the snapshot and history files.

Usage (from backend/):  uvicorn app.main:app --reload
"""

from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS, IST
from app.models import Ipo, Snapshot
from app.services import ipo_service

app = FastAPI(title="Indian IPO Tracker (local)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _snapshot() -> Snapshot:
    snapshot = ipo_service.load_snapshot()
    if snapshot is None:
        raise HTTPException(503, "No snapshot yet. Run: python -m app.collector")
    return snapshot


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.now(IST).isoformat()}


@app.get("/api/ipos")
def ipos() -> Snapshot:
    """The latest snapshot, identical to data/ipos.json served in production."""
    return _snapshot()


@app.get("/api/ipos/{ipo_id}")
def ipo(ipo_id: str) -> Ipo:
    for item in _snapshot().ipos:
        if item.id == ipo_id:
            return item
    raise HTTPException(404, f"IPO {ipo_id!r} not found")


@app.get("/api/ipos/{ipo_id}/history")
def ipo_history(ipo_id: str) -> list[dict]:
    return ipo_service.ipo_history(ipo_id)


@app.get("/api/ipos/{ipo_id}/gmp-history")
def ipo_gmp_history(ipo_id: str) -> list[dict]:
    return ipo_service.gmp_history(ipo_id)


@app.get("/api/history")
def history() -> list[dict]:
    return ipo_service.list_history()
