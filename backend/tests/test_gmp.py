from datetime import date, datetime, timedelta

import pytest

from app.config import IST
from app.models import Gmp, Ipo, RawGmpEntry
from app.services import gmp_service
from app.sources import gmp_feed
from app.sources.base import SourceError


def make_ipo(**kw):
    base = dict(id="acme", name="Acme Ltd", category="Mainboard", source="test")
    return Ipo(**{**base, **kw})


def test_calculation_uses_upper_band_when_no_issue_price():
    ipo = make_ipo(price_band_min=95, price_band_max=100)
    gmp = gmp_service.build_gmp(ipo, RawGmpEntry(name="Acme", gmp_median=25), "t")
    assert gmp.base_price == 100 and gmp.base_price_label == "upper price band"
    assert gmp.estimated_listing_price == 125
    assert gmp.percent == 25


def test_calculation_prefers_final_issue_price():
    ipo = make_ipo(price_band_max=100, issue_price=98)
    gmp = gmp_service.build_gmp(ipo, RawGmpEntry(name="Acme", gmp_median=10), "t")
    assert gmp.base_price == 98 and gmp.base_price_label == "issue price"


def test_missing_gmp_is_never_zero():
    ipo = make_ipo(price_band_max=100)
    assert gmp_service.build_gmp(ipo, RawGmpEntry(name="Acme", gmp_median=None), "t") is None


def test_no_price_means_no_calculation():
    gmp = gmp_service.build_gmp(make_ipo(), RawGmpEntry(name="Acme", gmp_median=10), "t")
    assert gmp.value == 10
    assert gmp.estimated_listing_price is None and gmp.percent is None


def test_apply_fills_supplementary_fields():
    ipo = make_ipo(price_band_max=100)
    entry = RawGmpEntry(name="Acme", gmp_median=5, issue_size="₹100 Cr", subscription=2.5)
    [updated] = gmp_service.apply_gmp([ipo], {"acme": entry}, "t")
    assert updated.issue_size == "₹100 Cr"
    assert updated.subscription == 2.5
    assert updated.supplementary_source == gmp_feed.SOURCE_NAME


def _old_gmp():
    return Gmp(value=7, source="gmptoday.in", updated_at="2026-12-01T10:00:00+05:30")


def test_carry_forward_keeps_old_gmp_for_unlisted_ipo():
    previous = [make_ipo(gmp=_old_gmp())]
    current = [make_ipo(listing_date=date(2026, 12, 30))]
    [ipo] = gmp_service.carry_forward(current, previous, date(2026, 12, 21), skip_ids=set())
    assert ipo.gmp.value == 7
    assert ipo.gmp.updated_at == "2026-12-01T10:00:00+05:30"


def test_carry_forward_skips_listed_ipo_and_fresh_matches():
    previous = [make_ipo(gmp=_old_gmp())]
    listed = [make_ipo(listing_date=date(2026, 12, 20))]
    assert gmp_service.carry_forward(listed, previous, date(2026, 12, 21), set())[0].gmp is None
    unlisted = [make_ipo()]
    assert gmp_service.carry_forward(unlisted, previous, date(2026, 12, 21), {"acme"})[0].gmp is None


def test_stale_feed_rejected(gmp_payload):
    gmp_payload["updated_at"] = (datetime.now(IST) - timedelta(days=5)).isoformat()
    with pytest.raises(SourceError, match="stale"):
        gmp_feed.parse(gmp_payload)


def test_sample_feed_is_noted(gmp_payload):
    result = gmp_feed.parse(gmp_payload)
    assert result.note == "sample feed: 3 of 18 tracked IPOs"
