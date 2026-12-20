"""Adapter for the rahulgokhale.in public IPO feed."""

import logging
from dataclasses import dataclass, field

from pydantic import ValidationError

from app.config import IPO_FEED_URL
from app.models import RawIpoFeed, RawIssue
from app.sources.base import SourceError, fetch_json

log = logging.getLogger(__name__)

SOURCE_KEY = "ipo_feed"
SOURCE_NAME = "rahulgokhale.in IPO feed"
SOURCE_PAGE = "https://rahulgokhale.in/pm/ipos/"
ATTRIBUTION = "IPO data: rahulgokhale.in (facts as published by SEBI, NSE, BSE)"


@dataclass
class IpoFeedResult:
    issues: list[RawIssue]
    source_updated_at: str | None
    declared_count: int | None
    invalid: list[str] = field(default_factory=list)


def fetch(url: str = IPO_FEED_URL) -> dict:
    return fetch_json(url, source_key=SOURCE_KEY)


def parse(payload: dict) -> IpoFeedResult:
    """Validate the envelope strictly and each record individually, skipping bad records."""
    try:
        feed = RawIpoFeed.model_validate(payload)
    except ValidationError as exc:
        raise SourceError(f"{SOURCE_KEY}: unexpected response structure: {exc}") from exc

    issues: list[RawIssue] = []
    invalid: list[str] = []
    for item in feed.issues:
        try:
            issues.append(RawIssue.model_validate(item))
        except ValidationError as exc:
            label = item.get("id") or item.get("name") or "<unknown>"
            invalid.append(str(label))
            log.warning("%s: skipping invalid record %s: %s", SOURCE_KEY, label, exc.errors()[:2])

    return IpoFeedResult(
        issues=issues,
        source_updated_at=feed.meta.updated_at,
        declared_count=feed.meta.count.issues,
        invalid=invalid,
    )
