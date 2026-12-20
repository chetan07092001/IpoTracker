"""Central configuration. All paths are resolved relative to the repository root."""

from datetime import timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
HISTORY_DIR = DATA_DIR / "history"
SNAPSHOT_PATH = DATA_DIR / "ipos.json"
GMP_HISTORY_PATH = DATA_DIR / "gmp_history.ndjson"
DB_PATH = DATA_DIR / "ipo_tracker.db"

IST = timezone(timedelta(hours=5, minutes=30))

SCHEMA_VERSION = 1

IPO_FEED_URL = "https://rahulgokhale.in/api/v1/ipos/latest.json"
GMP_FEED_URL = "https://gmptoday.in/api/gmp.json"

HTTP_TIMEOUT_SECONDS = 20.0
HTTP_USER_AGENT = "IndianIPOTracker/0.1 (personal research)"

# Reject a new snapshot if its record count falls below this fraction of the previous one.
MIN_RECORD_RATIO = 0.5

# Local dev origins allowed to call the FastAPI backend.
CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
