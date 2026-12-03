"""Бизнес-логика библиотеки: расчёт штрафов, сроков, проверка просрочки."""

from datetime import date, timedelta

# Ставка штрафа за день просрочки (руб.)
FINE_PER_DAY = 5
# Срок выдачи книги (дней)
LOAN_PERIOD_DAYS = 14


def calculate_fine(days_overdue: int) -> int:
    """
    Рассчитывает штраф за просрочку возврата книги.

    :param days_overdue: количество дней просрочки (>= 0)
    :return: сумма штрафа в рублях
    :raises ValueError: если days_overdue отрицательное
    """
    if days_overdue < 0:
        raise ValueError("days_overdue не может быть отрицательным")
    return days_overdue * FINE_PER_DAY


def calculate_due_date(issue_date: date) -> date:
    """Возвращает дату, к которой книгу нужно вернуть."""
    return issue_date + timedelta(days=LOAN_PERIOD_DAYS)


def is_overdue(due_date: date, today: date | None = None) -> bool:
    """Проверяет, просрочена ли книга на дату today (по умолчанию — сегодня)."""
    today = today or date.today()
    return today > due_date