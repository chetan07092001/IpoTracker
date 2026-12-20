"""Sanity checks that decide whether a freshly collected batch may replace the previous snapshot."""

from app.config import MIN_RECORD_RATIO
from app.models import Ipo

MAX_INVALID_RATIO = 0.10
MIN_DATED_RATIO = 0.90


def check_ipo_batch(
    ipos: list[Ipo],
    *,
    invalid_count: int,
    declared_count: int | None,
    previous_count: int | None,
) -> list[str]:
    """Return a list of problems. An empty list means the batch is acceptable."""
    problems: list[str] = []
    count = len(ipos)

    if count == 0:
        return ["no valid IPO records"]

    received = count + invalid_count
    if invalid_count / received > MAX_INVALID_RATIO:
        problems.append(f"{invalid_count} of {received} records failed validation")

    if declared_count and count < declared_count * (1 - MAX_INVALID_RATIO):
        problems.append(f"only {count} usable records but source declares {declared_count}")

    if previous_count and count < previous_count * MIN_RECORD_RATIO:
        problems.append(f"record count dropped from {previous_count} to {count}")

    dated = sum(1 for ipo in ipos if ipo.open_date or ipo.close_date)
    if dated / count < MIN_DATED_RATIO:
        problems.append(f"only {dated} of {count} records have open/close dates")

    return problems
