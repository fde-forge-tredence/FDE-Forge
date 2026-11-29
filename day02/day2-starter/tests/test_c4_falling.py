from datetime import date, timedelta

from c4_falling import falling_stores
from store_days import StoreDay

START = date(2015, 7, 13)  # Monday; data runs 14 days to Sun 26 Jul


def two_weeks(store, week1, week2, closed=()):
    rows = []
    for i in range(14):
        d = START + timedelta(days=i)
        is_open = d.weekday() != 6 and i not in closed
        sales = (week1 if i < 7 else week2) if is_open else 0
        rows.append(StoreDay(store, d, sales, sales // 10, is_open, False))
    return rows


def test_finds_the_store_that_fell_and_ignores_the_steady_one():
    days = two_weeks(1, 5000, 5000) + two_weeks(2, 5000, 4000)
    assert falling_stores(days) == [(2, -20.0)]


def test_closed_days_are_not_a_fall():
    # store 3 was shut 3 days for a refit in week 2, same sales when open
    days = two_weeks(3, 5000, 5000, closed=(8, 9, 10))
    assert falling_stores(days) == []


def test_worst_first_and_threshold_is_inclusive():
    days = two_weeks(4, 5000, 4500) + two_weeks(5, 5000, 3000)
    assert falling_stores(days) == [(5, -40.0), (4, -10.0)]


def test_custom_threshold():
    days = two_weeks(6, 5000, 4750)
    assert falling_stores(days, threshold_pct=-5.0) == [(6, -5.0)]
    assert falling_stores(days) == []


def test_empty_input():
    assert falling_stores([]) == []
