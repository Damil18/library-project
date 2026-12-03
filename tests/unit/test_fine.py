"""Unit-тесты: быстрые, без БД и сети."""

from datetime import date

import pytest

from books.service import calculate_fine, calculate_due_date, is_overdue


@pytest.mark.unit
def test_fine_positive():
    assert calculate_fine(10) == 50


@pytest.mark.unit
def test_fine_zero():
    assert calculate_fine(0) == 0


@pytest.mark.unit
def test_fine_negative_raises():
    with pytest.raises(ValueError):
        calculate_fine(-1)


@pytest.mark.unit
def test_due_date_is_14_days():
    assert calculate_due_date(date(2024, 1, 1)) == date(2024, 1, 15)


@pytest.mark.unit
def test_is_overdue_true():
    assert is_overdue(date(2024, 1, 1), today=date(2024, 1, 2)) is True


@pytest.mark.unit
def test_is_overdue_false():
    assert is_overdue(date(2024, 1, 5), today=date(2024, 1, 2)) is False