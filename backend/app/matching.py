"""Conservative matching of GMP records to IPO records.

Rule (see plan.md §4.2):
1. Match on exchange symbol when both records have one.
2. Otherwise require the same normalized name (or brand) AND corroboration: overlapping
   open/close dates, or — when the GMP record has no dates — an equal upper price.
3. Anything ambiguous (several candidates, or one GMP record claimed twice) is left unmatched.
"""

import logging
import re

from app.models import Ipo, RawGmpEntry

log = logging.getLogger(__name__)

_NOISE_WORDS = {"limited", "ltd", "ipo", "the", "pvt", "private", "sme"}


def normalize_name(name: str | None) -> str:
    if not name:
        return ""
    text = name.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return " ".join(word for word in text.split() if word not in _NOISE_WORDS)


def _dates_overlap(ipo: Ipo, entry: RawGmpEntry) -> bool:
    if not (ipo.open_date and ipo.close_date and entry.open_date and entry.close_date):
        return False
    return entry.open_date <= ipo.close_date and ipo.open_date <= entry.close_date


def _price_agrees(ipo: Ipo, entry: RawGmpEntry) -> bool:
    if entry.price_band is None:
        return False
    return entry.price_band in {p for p in (ipo.price_band_max, ipo.issue_price) if p is not None}


def _corroborated(ipo: Ipo, entry: RawGmpEntry) -> bool:
    if entry.open_date or entry.close_date:
        return _dates_overlap(ipo, entry)
    return _price_agrees(ipo, entry)


def _category_compatible(ipo: Ipo, entry: RawGmpEntry) -> bool:
    return not entry.type or entry.type.strip().lower() == ipo.category.lower()


def match_gmp(ipos: list[Ipo], entries: list[RawGmpEntry]) -> tuple[dict[str, RawGmpEntry], list[str]]:
    """Return ({ipo_id: entry}, [unmatched entry names])."""
    by_symbol: dict[str, list[Ipo]] = {}
    by_name: dict[str, list[Ipo]] = {}
    for ipo in ipos:
        for symbol in {ipo.nse_symbol, ipo.bse_symbol} - {None}:
            by_symbol.setdefault(symbol.upper(), []).append(ipo)
        for key in {normalize_name(ipo.name), normalize_name(ipo.brand)} - {""}:
            by_name.setdefault(key, []).append(ipo)

    proposals: dict[str, list[RawGmpEntry]] = {}
    unmatched: list[str] = []
    for entry in entries:
        candidates = by_symbol.get(entry.symbol.upper(), []) if entry.symbol else []
        if not candidates:
            candidates = [
                ipo
                for ipo in by_name.get(normalize_name(entry.name), [])
                if _category_compatible(ipo, entry) and _corroborated(ipo, entry)
            ]
        unique = {ipo.id: ipo for ipo in candidates}
        if len(unique) == 1:
            proposals.setdefault(next(iter(unique)), []).append(entry)
        else:
            reason = "ambiguous" if unique else "no match"
            log.info("GMP %s for %r", reason, entry.name)
            unmatched.append(entry.name)

    matches: dict[str, RawGmpEntry] = {}
    for ipo_id, claimed in proposals.items():
        if len(claimed) == 1:
            matches[ipo_id] = claimed[0]
        else:
            log.info("GMP ambiguous: %d GMP records matched IPO %s", len(claimed), ipo_id)
            unmatched.extend(entry.name for entry in claimed)
    return matches, unmatched
