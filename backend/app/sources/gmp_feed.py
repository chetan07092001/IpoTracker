"""Adapter for the gmptoday.in public GMP feed (unofficial, speculative data)."""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from pydantic import ValidationError

from app.config import GMP_FEED_URL, IST
from app.models import RawGmpEntry, RawGmpFeed
from app.sources.base import SourceError, fetch_json

log = logging.getLogger(__name__)

SOURCE_KEY = "gmp_feed"
SOURCE_NAME = "gmptoday.in"
SOURCE_PAGE = "https://gmptoday.in/"
ATTRIBUTION = "GMP data: gmptoday.in (CC BY 4.0) — unofficial and speculative"

MAX_AGE = timedelta(hours=48)


@dataclass
class GmpFeedResult:
    entries: list[RawGmpEntry]
    updated_at: str
    note: str | None = None
    invalid: list[str] = field(default_factory=list)


def fetch(url: str = GMP_FEED_URL) -> dict:
    return fetch_json(url, source_key=SOURCE_KEY)


def parse(payload: dict, *, now: datetime | None = None) -> GmpFeedResult:
    try:
        feed = RawGmpFeed.model_validate(payload)
    except ValidationError as exc:
        raise SourceError(f"{SOURCE_KEY}: unexpected response structure: {exc}") from exc

    try:
        updated = datetime.fromisoformat(feed.updated_at)
    except ValueError as exc:
        raise SourceError(f"{SOURCE_KEY}: unparseable updated_at {feed.updated_at!r}") from exc
    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=IST)
    age = (now or datetime.now(IST)) - updated
    if age > MAX_AGE:
        raise SourceError(f"{SOURCE_KEY}: data is stale (updated {feed.updated_at})")

    entries: list[RawGmpEntry] = []
    invalid: list[str] = []
    for item in feed.ipos:
        try:
            entries.append(RawGmpEntry.model_validate(item))
        except ValidationError as exc:
            label = item.get("slug") or item.get("name") or "<unknown>"
            invalid.append(str(label))
            log.warning("%s: skipping invalid record %s: %s", SOURCE_KEY, label, exc.errors()[:2])

    note = None
    if feed.sample:
        note = f"sample feed: {feed.n_ipos_in_sample or len(entries)} of {feed.n_ipos_tracked or '?'} tracked IPOs"

    return GmpFeedResult(entries=entries, updated_at=feed.updated_at, note=note, invalid=invalid)
