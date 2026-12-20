"""Shared HTTP fetching for all source adapters."""

import json
import logging
import time
from datetime import datetime
from pathlib import Path

import httpx

from app.config import HTTP_TIMEOUT_SECONDS, HTTP_USER_AGENT, IST, RAW_DIR

log = logging.getLogger(__name__)

RAW_FILES_TO_KEEP = 20


class SourceError(Exception):
    """Raised when a source cannot be fetched or its payload is unusable."""


def fetch_json(url: str, *, source_key: str, retries: int = 2, raw_dir: Path = RAW_DIR) -> dict:
    """GET a JSON document, retrying transient failures, and save the raw body for debugging."""
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with httpx.Client(
                timeout=HTTP_TIMEOUT_SECONDS,
                headers={"User-Agent": HTTP_USER_AGENT, "Accept": "application/json"},
                follow_redirects=True,
            ) as client:
                response = client.get(url)
                response.raise_for_status()
            _save_raw(response.text, source_key, raw_dir)
            return response.json()
        except (httpx.HTTPError, json.JSONDecodeError) as exc:
            last_error = exc
            log.warning("%s: attempt %d failed: %s", source_key, attempt + 1, exc)
            # Client errors (4xx) will not fix themselves on retry.
            if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code < 500:
                break
            if attempt < retries:
                time.sleep(2 ** attempt)
    raise SourceError(f"{source_key}: {last_error}") from last_error


def _save_raw(body: str, source_key: str, raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(IST).strftime("%Y%m%d-%H%M%S")
    (raw_dir / f"{source_key}-{stamp}.json").write_text(body, encoding="utf-8")
    old = sorted(raw_dir.glob(f"{source_key}-*.json"))[:-RAW_FILES_TO_KEEP]
    for path in old:
        path.unlink(missing_ok=True)
