"""Working-day counting. Product decision: Friday and Saturday are the weekend, leave counts Sunday-Thursday.

Calendar used (2026): Sun 6 Dec, Mon 7, Tue 8, Wed 9, Thu 10, Fri 11, Sat 12, Sun 13 Dec.
"""
from datetime import date

import pytest

from app import rules


@pytest.mark.parametrize(
    "start,end,expected",
    [
        (date(2026, 12, 6), date(2026, 12, 10), 5),    # Sunday to Thursday
        (date(2026, 12, 6), date(2026, 12, 6), 1),     # single working day
        (date(2026, 12, 6), date(2026, 12, 17), 10),   # two full working weeks
        (date(2026, 12, 10), date(2026, 12, 13), 2),   # Thursday to Sunday: the weekend is skipped
    ],
)
def test_working_days_skip_the_weekend(start, end, expected):
    """TC-LVE-01 | Brief | Leave counts Sunday to Thursday and skips Friday and Saturday"""
    assert rules.working_days(start, end) == expected


@pytest.mark.parametrize("day", [date(2026, 12, 11), date(2026, 12, 12)])
def test_a_weekend_day_counts_as_zero(day):
    """TC-LVE-02 | Brief | A Friday or a Saturday on its own is zero working days"""
    assert rules.working_days(day, day) == 0


def test_a_range_across_a_year_end():
    """TC-LVE-03 | Brief | 27 Dec 2026 (Sun) to 7 Jan 2027 (Thu) is 10 working days"""
    assert rules.working_days(date(2026, 12, 27), date(2027, 1, 7)) == 10
