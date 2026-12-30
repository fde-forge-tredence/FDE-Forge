"""Challenge A: split, metrics, baselines."""
import math

import numpy as np
import pandas as pd
import pytest

from src.data import CUTOFF, load_sales, open_days
from src.evaluate import baseline_last_week, baseline_store_weekday, mae, mape, rmspe, time_split
from tests.helpers import frame


def test_a1_time_split_small():
    df = frame([(1, "2015-06-18", 10), (1, "2015-06-19", 20), (1, "2015-06-20", 30)])
    train, valid = time_split(df, "2015-06-19")
    assert list(train.Sales) == [10, 20]
    assert list(valid.Sales) == [30]
    assert list(valid.index) == [0]


def test_a1_time_split_real():
    train, valid = time_split(open_days(load_sales()), CUTOFF)
    assert (len(train), len(valid)) == (45828, 2287)
    assert train.Date.max() < valid.Date.min()


def test_a2_mae():
    assert mae([100, 200], [110, 180]) == pytest.approx(15.0)


def test_a3_mape():
    assert mape([100, 200, 0], [110, 180, 50]) == pytest.approx(10.0)


def test_a4_rmspe():
    # errors 0.1 and -0.3 -> squares 0.01 and 0.09 -> mean 0.05 -> root 0.2236
    assert rmspe([100, 100, 0], [90, 130, 7]) == pytest.approx(22.36, abs=0.01)


def test_a4_rmspe_punishes_big_misses_more_than_mape():
    actual = [100, 100, 100, 100]
    even, one_big = [90, 110, 90, 110], [100, 100, 100, 60]
    assert mape(actual, even) == pytest.approx(mape(actual, one_big))
    assert rmspe(actual, one_big) > rmspe(actual, even)


def test_a5_baseline_last_week():
    hist = frame([(1, "2015-07-01", 500), (2, "2015-07-01", 900), (1, "2015-07-08", 700)])
    rows = frame([(1, "2015-07-08", 700), (2, "2015-07-08", 1), (1, "2015-07-09", 1)])
    got = baseline_last_week(hist, rows)
    assert list(got.index) == [0, 1, 2]
    assert got[0] == 500 and got[1] == 900 and math.isnan(got[2])


def test_a6_baseline_store_weekday():
    train = pd.DataFrame({"Store": [1, 1, 1, 2], "DayOfWeek": [1, 1, 2, 1], "Sales": [100, 300, 50, 80]})
    rows = pd.DataFrame({"Store": [2, 1, 1], "DayOfWeek": [1, 2, 1]}, index=[5, 6, 7])
    got = baseline_store_weekday(train, rows)
    assert list(got.index) == [5, 6, 7]
    assert list(got) == [80, 50, 200]


def test_a_end_to_end_baselines():
    history = open_days(load_sales())
    train, valid = time_split(history, CUTOFF)
    base = baseline_store_weekday(train, valid)
    assert rmspe(valid.Sales, base) == pytest.approx(23.04, abs=0.01)
    last = baseline_last_week(history, valid)
    has = last.notna()
    assert has.sum() == 2281
    assert rmspe(valid.Sales[has], last[has]) == pytest.approx(38.24, abs=0.01)
