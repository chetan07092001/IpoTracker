"""Pydantic models for raw source payloads and the normalized snapshot.

Raw models are deliberately lenient (unknown fields are ignored, most fields optional) so that
additive upstream changes do not break collection. Required fields are the minimum needed to
produce a useful record.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict

# ---------------------------------------------------------------------------
# Raw: rahulgokhale.in IPO feed
# ---------------------------------------------------------------------------


class _Lenient(BaseModel):
    model_config = ConfigDict(extra="ignore")


class RawPriceRange(_Lenient):
    min: float | None = None
    max: float | None = None
    text: str | None = None


class RawSymbols(_Lenient):
    nse: str | None = None
    bse: str | None = None


class RawDates(_Lenient):
    open: date | None = None
    close: date | None = None
    allotment: date | None = None
    allotment_expected: bool | None = None
    listing: date | None = None
    listing_expected: bool | None = None


class RawProspectus(_Lenient):
    rhp: str | None = None
    drhp: str | None = None


class RawIssue(_Lenient):
    id: str
    name: str
    brand: str | None = None
    board: str
    exchanges: list[str] = []
    symbol: RawSymbols = RawSymbols()
    isin: str | None = None
    face_value: float | None = None
    price_band: RawPriceRange | None = None
    issue_price: RawPriceRange | None = None
    lot_size: int | None = None
    min_investment: float | None = None
    shares_offered: int | None = None
    dates: RawDates = RawDates()
    status: str | None = None
    industry: str | None = None
    prospectus: RawProspectus = RawProspectus()


class RawIpoFeedCount(_Lenient):
    issues: int | None = None


class RawIpoFeedMeta(_Lenient):
    updated_at: str | None = None
    count: RawIpoFeedCount = RawIpoFeedCount()


class RawIpoFeed(_Lenient):
    """Top-level envelope. `issues` is kept as raw dicts so one bad record can be skipped."""

    meta: RawIpoFeedMeta
    issues: list[dict]


# ---------------------------------------------------------------------------
# Raw: gmptoday.in GMP feed
# ---------------------------------------------------------------------------


class RawGmpEntry(_Lenient):
    name: str
    slug: str | None = None
    url: str | None = None
    type: str | None = None
    symbol: str | None = None
    open_date: date | None = None
    close_date: date | None = None
    price_band: float | None = None
    lot_size: int | None = None
    issue_size: str | None = None
    gmp_median: float | None = None
    gmp_min: float | None = None
    gmp_max: float | None = None
    gmp_sources: int | None = None
    subscription: float | None = None


class RawGmpFeed(_Lenient):
    updated_at: str
    source: str | None = None
    sample: bool | None = None
    n_ipos_in_sample: int | None = None
    n_ipos_tracked: int | None = None
    ipos: list[dict]


# ---------------------------------------------------------------------------
# Normalized snapshot (data/ipos.json)
# ---------------------------------------------------------------------------

Category = Literal["Mainboard", "SME"]


class Gmp(BaseModel):
    """Unofficial grey market premium, as published by the GMP source. Never fabricated."""

    value: float
    min: float | None = None
    max: float | None = None
    trackers: int | None = None
    base_price: float | None = None
    base_price_label: str | None = None
    estimated_listing_price: float | None = None
    percent: float | None = None
    source: str
    source_url: str | None = None
    updated_at: str


class Ipo(BaseModel):
    id: str
    name: str
    brand: str | None = None
    symbol: str | None = None
    nse_symbol: str | None = None
    bse_symbol: str | None = None
    exchanges: list[str] = []
    category: Category
    isin: str | None = None
    industry: str | None = None

    open_date: date | None = None
    close_date: date | None = None
    allotment_date: date | None = None
    listing_date: date | None = None
    listing_date_expected: bool | None = None

    price_band_min: float | None = None
    price_band_max: float | None = None
    issue_price: float | None = None
    face_value: float | None = None
    lot_size: int | None = None
    min_investment: float | None = None
    shares_offered: int | None = None
    issue_size: str | None = None
    subscription: float | None = None
    # Source of issue_size/subscription when they come from a feed other than `source`.
    supplementary_source: str | None = None

    gmp: Gmp | None = None

    prospectus_url: str | None = None
    source: str
    source_url: str | None = None


class SourceHealth(BaseModel):
    last_attempt: str | None = None
    last_success: str | None = None
    last_error: str | None = None
    source_updated_at: str | None = None
    record_count: int | None = None
    note: str | None = None


class Snapshot(BaseModel):
    schema_version: int
    generated_at: str
    attribution: list[str] = []
    source_health: dict[str, SourceHealth] = {}
    ipos: list[Ipo] = []
