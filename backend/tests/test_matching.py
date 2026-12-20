from datetime import date

from app.matching import match_gmp, normalize_name
from app.models import Ipo, RawGmpEntry
from app.sources import gmp_feed


def ipo(id_, name, open_=None, close=None, band=None, category="Mainboard", symbol=None):
    return Ipo(
        id=id_, name=name, category=category, open_date=open_, close_date=close,
        price_band_max=band, nse_symbol=symbol, source="test",
    )


def test_normalize_name():
    assert normalize_name("Supreet Chemicals Limited") == "supreet chemicals"
    assert normalize_name("Supreet Chemicals Ltd.") == "supreet chemicals"
    assert normalize_name("A&B Foods IPO") == "a and b foods"
    assert normalize_name(None) == ""


def test_real_sample_matches_by_name_and_price(ipos, gmp_payload):
    result = gmp_feed.parse(gmp_payload)
    matches, unmatched = match_gmp(ipos, result.entries)

    # Supreet has no dates in the GMP feed; it is corroborated by the upper price band (142).
    assert set(matches) == {"supreetchemicals"}
    # The other two sample IPOs are not in the trimmed IPO fixture.
    assert sorted(unmatched) == ["Anjali Labtech", "Carlsberg India"]


def test_name_match_without_corroboration_is_rejected():
    ipos = [ipo("acme", "Acme Ltd", date(2026, 1, 1), date(2026, 1, 3), band=100)]
    entry = RawGmpEntry(name="Acme", open_date=date(2026, 5, 1), close_date=date(2026, 5, 3))
    matches, unmatched = match_gmp(ipos, [entry])
    assert matches == {} and unmatched == ["Acme"]


def test_name_match_with_overlapping_dates():
    ipos = [ipo("acme", "Acme Ltd", date(2026, 1, 1), date(2026, 1, 3))]
    entry = RawGmpEntry(name="Acme Limited", open_date=date(2026, 1, 1), close_date=date(2026, 1, 3))
    matches, _ = match_gmp(ipos, [entry])
    assert set(matches) == {"acme"}


def test_ambiguous_name_is_not_matched():
    ipos = [
        ipo("acme1", "Acme Ltd", band=100),
        ipo("acme2", "Acme Limited", band=100),
    ]
    entry = RawGmpEntry(name="Acme", price_band=100)
    matches, unmatched = match_gmp(ipos, [entry])
    assert matches == {} and unmatched == ["Acme"]


def test_category_mismatch_is_not_matched():
    ipos = [ipo("acme", "Acme Ltd", band=100, category="SME")]
    entry = RawGmpEntry(name="Acme", type="Mainboard", price_band=100)
    assert match_gmp(ipos, [entry])[0] == {}


def test_symbol_match_takes_priority():
    ipos = [ipo("x", "Completely Different Name", symbol="ACME")]
    entry = RawGmpEntry(name="Acme", symbol="acme")
    assert set(match_gmp(ipos, [entry])[0]) == {"x"}


def test_two_gmp_records_claiming_one_ipo_are_rejected():
    ipos = [ipo("acme", "Acme Ltd", band=100)]
    entries = [RawGmpEntry(name="Acme", price_band=100), RawGmpEntry(name="Acme Ltd", price_band=100)]
    matches, unmatched = match_gmp(ipos, entries)
    assert matches == {} and len(unmatched) == 2
