"""Challenge B: calendar, lag and rolling features."""
import math

import pandas as pd
import pytest

from src.data import load_next_week, load_sales, open_days
from src.features import add_calendar, add_lag, add_rolling_mean
from tests.helpers import frame


def test_b1_add_calendar():
    rows = frame([(1, "2015-07-31", 1), (1, "2015-01-01", 1)])
    out = add_calendar(rows)
    assert list(out.Year) == [2015, 2015]
    assert list(out.Month) == [7, 1]
    assert list(out.Day) == [31, 1]
    assert list(out.WeekOfYear) == [31, 1]
    assert "Year" not in rows.columns


def test_b2_add_lag():
    hist = frame([(1, "2015-07-01", 500), (2, "2015-07-01", 900)])
    rows = frame([(2, "2015-07-08", 0), (1, "2015-07-08", 0), (1, "2015-07-09", 0)])
    out = add_lag(rows, hist, 7)
    assert list(out.Store) == [2, 1, 1]
    assert out.lag_7[0] == 900 and out.lag_7[1] == 500 and math.isnan(out.lag_7[2])


def test_b2_add_lag_any_days():
    hist = frame([(1, "2015-07-01", 500)])
    rows = frame([(1, "2015-07-15", 0)])
    assert add_lag(rows, hist, 14).lag_14[0] == 500


def test_b3_add_rolling_mean_window_and_gap():
    # Sales on 1, 2 and 10 Jul. Row on 12 Jul, window 3, gap 2 -> days 8, 9, 10 Jul -> only 10 Jul counts.
    hist = frame([(1, "2015-07-01", 100), (1, "2015-07-02", 300), (1, "2015-07-10", 60)])
    rows = frame([(1, "2015-07-12", 0), (1, "2015-07-05", 0)])
    out = add_rolling_mean(rows, hist, window=3, gap=2)
    assert list(out.Store) == [1, 1]
    assert out.roll_3[0] == 60
    # 5 Jul, gap 2 -> window ends 3 Jul -> days 1, 2, 3 Jul -> (100 + 300) / 2
    assert out.roll_3[1] == 200


def test_b3_rolling_never_uses_the_last_gap_days():
    hist = frame([(1, "2015-07-01", 100), (1, "2015-07-09", 99999)])
    rows = frame([(1, "2015-07-10", 0)])
    out = add_rolling_mean(rows, hist, window=28, gap=7)
    assert out.roll_28[0] == 100


def test_b_real_store_1_last_day():
    history = open_days(load_sales())
    row = history[(history.Store == 1) & (history.Date == "2015-07-31")].reset_index(drop=True)
    out = add_rolling_mean(add_lag(row, history, 7), history, 28, 7)
    assert out.lag_7[0] == 3706
    assert out.roll_28[0] == pytest.approx(4403.13, abs=0.01)


def test_b_next_week_has_features():
    history = open_days(load_sales())
    rows = add_rolling_mean(add_lag(load_next_week(), history, 7), history, 28, 7)
    open_rows = rows[rows.Open == 1]
    assert open_rows.roll_28.notna().all()
