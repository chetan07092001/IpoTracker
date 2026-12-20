"""Convert source-specific records into the internal `Ipo` structure."""

import logging

from app.models import Ipo, RawIssue
from app.sources import ipo_feed

log = logging.getLogger(__name__)

_BOARDS = {"mainboard": "Mainboard", "sme": "SME"}


def normalize_issue(raw: RawIssue) -> Ipo | None:
    category = _BOARDS.get(raw.board.strip().lower())
    if category is None:
        log.warning("Unknown board %r for %s; skipping", raw.board, raw.id)
        return None

    dates = raw.dates
    if dates.open and dates.close and dates.close < dates.open:
        log.warning("close_date before open_date for %s; skipping", raw.id)
        return None

    band = raw.price_band
    issue_price = raw.issue_price.max if raw.issue_price else None

    return Ipo(
        id=raw.id,
        name=raw.name.strip(),
        brand=raw.brand,
        symbol=raw.symbol.nse or raw.symbol.bse,
        nse_symbol=raw.symbol.nse,
        bse_symbol=raw.symbol.bse,
        exchanges=raw.exchanges,
        category=category,
        isin=raw.isin,
        industry=raw.industry,
        open_date=dates.open,
        close_date=dates.close,
        allotment_date=dates.allotment,
        listing_date=dates.listing,
        listing_date_expected=dates.listing_expected,
        price_band_min=band.min if band else None,
        price_band_max=band.max if band else None,
        issue_price=issue_price,
        face_value=raw.face_value,
        lot_size=raw.lot_size,
        min_investment=raw.min_investment,
        shares_offered=raw.shares_offered,
        prospectus_url=raw.prospectus.rhp or raw.prospectus.drhp,
        source=ipo_feed.SOURCE_NAME,
        source_url=ipo_feed.SOURCE_PAGE,
    )


def _filled(ipo: Ipo) -> int:
    return sum(value is not None for value in ipo.model_dump().values())


def dedupe(ipos: list[Ipo]) -> list[Ipo]:
    """Keep one record per id, preferring the most complete one."""
    by_id: dict[str, Ipo] = {}
    for ipo in ipos:
        existing = by_id.get(ipo.id)
        if existing is None:
            by_id[ipo.id] = ipo
        else:
            log.warning("Duplicate IPO id %s", ipo.id)
            if _filled(ipo) > _filled(existing):
                by_id[ipo.id] = ipo
    return list(by_id.values())


def normalize_issues(raws: list[RawIssue]) -> list[Ipo]:
    normalized = [ipo for raw in raws if (ipo := normalize_issue(raw)) is not None]
    return dedupe(normalized)
