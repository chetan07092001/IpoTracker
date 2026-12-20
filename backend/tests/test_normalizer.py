import copy
from datetime import date

import pytest

from app import normalizer
from app.sources import ipo_feed
from app.sources.base import SourceError


def test_parse_and_normalize_real_sample(ipo_payload):
    result = ipo_feed.parse(ipo_payload)
    assert result.invalid == []
    ipos = normalizer.normalize_issues(result.issues)

    assert len(ipos) == len(ipo_payload["issues"])
    assert {i.category for i in ipos} == {"Mainboard", "SME"}

    supreet = next(i for i in ipos if i.id == "supreetchemicals")
    assert supreet.name == "Supreet Chemicals Limited"
    assert supreet.symbol == "SUPREET"
    assert supreet.open_date == date(2026, 12, 22)
    assert supreet.close_date == date(2026, 12, 24)
    assert (supreet.price_band_min, supreet.price_band_max) == (134, 142)
    assert supreet.lot_size == 105
    assert supreet.prospectus_url.startswith("https://www.sebi.gov.in/")


def test_missing_optional_fields_stay_none(ipo_payload):
    payload = copy.deepcopy(ipo_payload)
    issue = payload["issues"][0]
    for key in ("lot_size", "price_band", "issue_price", "symbol", "prospectus"):
        issue.pop(key, None)
    ipo = normalizer.normalize_issues(ipo_feed.parse(payload).issues)[0]

    assert ipo.lot_size is None
    assert ipo.price_band_min is None and ipo.price_band_max is None
    assert ipo.symbol is None
    assert ipo.prospectus_url is None


def test_invalid_record_is_skipped_not_fatal(ipo_payload):
    payload = copy.deepcopy(ipo_payload)
    payload["issues"].append({"id": "broken"})  # no name/board
    result = ipo_feed.parse(payload)
    assert result.invalid == ["broken"]
    assert len(result.issues) == len(ipo_payload["issues"])


def test_bad_envelope_raises(ipo_payload):
    with pytest.raises(SourceError):
        ipo_feed.parse({"unexpected": True})


def test_unknown_board_and_inverted_dates_are_dropped(ipo_payload):
    payload = copy.deepcopy(ipo_payload)
    payload["issues"][0]["board"] = "Debt"
    payload["issues"][1]["dates"]["open"] = "2026-12-30"
    payload["issues"][1]["dates"]["close"] = "2026-12-01"
    ipos = normalizer.normalize_issues(ipo_feed.parse(payload).issues)
    assert len(ipos) == len(ipo_payload["issues"]) - 2


def test_duplicates_keep_most_complete(ipo_payload):
    payload = copy.deepcopy(ipo_payload)
    sparse = copy.deepcopy(payload["issues"][0])
    sparse["lot_size"] = None
    payload["issues"].insert(0, sparse)
    ipos = normalizer.normalize_issues(ipo_feed.parse(payload).issues)

    matching = [i for i in ipos if i.id == sparse["id"]]
    assert len(matching) == 1
    assert matching[0].lot_size is not None
