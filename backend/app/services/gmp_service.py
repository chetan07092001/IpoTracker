"""Attach sourced GMP data to IPO records and compute indicative figures.

Indicative listing price = base price + GMP, where base price is the final issue price if
published, otherwise the upper end of the price band. The base used is stored with the result.
"""

from datetime import date

from app.models import Gmp, Ipo, RawGmpEntry
from app.sources import gmp_feed


def base_price(ipo: Ipo) -> tuple[float | None, str | None]:
    if ipo.issue_price:
        return ipo.issue_price, "issue price"
    if ipo.price_band_max:
        return ipo.price_band_max, "upper price band"
    return None, None


def build_gmp(ipo: Ipo, entry: RawGmpEntry, updated_at: str) -> Gmp | None:
    if entry.gmp_median is None:
        return None  # never treat missing GMP as zero
    price, label = base_price(ipo)
    estimate = percent = None
    if price and price > 0:
        estimate = round(price + entry.gmp_median, 2)
        percent = round(entry.gmp_median / price * 100, 2)
    return Gmp(
        value=entry.gmp_median,
        min=entry.gmp_min,
        max=entry.gmp_max,
        trackers=entry.gmp_sources,
        base_price=price,
        base_price_label=label,
        estimated_listing_price=estimate,
        percent=percent,
        source=gmp_feed.SOURCE_NAME,
        source_url=entry.url or gmp_feed.SOURCE_PAGE,
        updated_at=updated_at,
    )


def apply_gmp(ipos: list[Ipo], matches: dict[str, RawGmpEntry], updated_at: str) -> list[Ipo]:
    result = []
    for ipo in ipos:
        entry = matches.get(ipo.id)
        if entry is None:
            result.append(ipo)
            continue
        update: dict = {"gmp": build_gmp(ipo, entry, updated_at)}
        if ipo.issue_size is None and entry.issue_size:
            update["issue_size"] = entry.issue_size
            update["supplementary_source"] = gmp_feed.SOURCE_NAME
        if entry.subscription is not None:
            update["subscription"] = entry.subscription
            update["supplementary_source"] = gmp_feed.SOURCE_NAME
        result.append(ipo.model_copy(update=update))
    return result


def carry_forward(ipos: list[Ipo], previous: list[Ipo], today: date, skip_ids: set[str]) -> list[Ipo]:
    """Keep the last sourced GMP (with its original timestamp) for IPOs not yet listed.

    Used when the GMP source fails, or when an IPO drops out of the GMP feed. The original
    `updated_at` is preserved so the dashboard can show how old the figure is.
    """
    previous_by_id = {ipo.id: ipo for ipo in previous}
    result = []
    for ipo in ipos:
        old = previous_by_id.get(ipo.id)
        listed = ipo.listing_date is not None and ipo.listing_date <= today
        if ipo.id in skip_ids or old is None or listed or old.gmp is None or ipo.gmp is not None:
            result.append(ipo)
            continue
        result.append(
            ipo.model_copy(
                update={
                    "gmp": old.gmp,
                    "issue_size": ipo.issue_size or old.issue_size,
                    "subscription": old.subscription,
                    "supplementary_source": old.supplementary_source,
                }
            )
        )
    return result
