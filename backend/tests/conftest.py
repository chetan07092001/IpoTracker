import json
from datetime import datetime
from pathlib import Path

import pytest

from app import normalizer
from app.config import IST
from app.sources import ipo_feed

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def ipo_payload() -> dict:
    """Trimmed real response from the rahulgokhale.in IPO feed."""
    return json.loads((FIXTURES / "ipo_feed_sample.json").read_text(encoding="utf-8"))


@pytest.fixture
def gmp_payload() -> dict:
    """Real response from gmptoday.in/api/gmp.json, re-stamped as fresh so staleness checks pass."""
    payload = json.loads((FIXTURES / "gmp_feed_sample.json").read_text(encoding="utf-8"))
    payload["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    return payload


@pytest.fixture
def ipos(ipo_payload):
    return normalizer.normalize_issues(ipo_feed.parse(ipo_payload).issues)
