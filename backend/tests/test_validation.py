from datetime import date

from app.models import Ipo
from app.validation import check_ipo_batch


def make_ipos(n: int, dated: bool = True) -> list[Ipo]:
    return [
        Ipo(
            id=f"ipo{i}",
            name=f"IPO {i}",
            category="Mainboard",
            open_date=date(2026, 12, 1) if dated else None,
            source="test",
        )
        for i in range(n)
    ]


def test_healthy_batch_passes():
    assert check_ipo_batch(make_ipos(100), invalid_count=0, declared_count=100, previous_count=95) == []


def test_empty_batch_rejected():
    assert check_ipo_batch([], invalid_count=0, declared_count=None, previous_count=None)


def test_large_drop_vs_previous_rejected():
    problems = check_ipo_batch(make_ipos(40), invalid_count=0, declared_count=None, previous_count=100)
    assert any("dropped" in p for p in problems)


def test_many_invalid_records_rejected():
    problems = check_ipo_batch(make_ipos(80), invalid_count=20, declared_count=None, previous_count=None)
    assert any("failed validation" in p for p in problems)


def test_fewer_than_declared_rejected():
    problems = check_ipo_batch(make_ipos(50), invalid_count=0, declared_count=100, previous_count=None)
    assert any("declares" in p for p in problems)


def test_undated_records_rejected():
    problems = check_ipo_batch(make_ipos(10, dated=False), invalid_count=0, declared_count=None, previous_count=None)
    assert any("dates" in p for p in problems)
