"""Challenge A: split by time, score a forecast, and build two baselines."""
import numpy as np
import pandas as pd


def time_split(df, cutoff):
    """Split rows by date.

    train = rows with Date on or before cutoff.
    valid = rows with Date after cutoff.
    Return (train, valid), each with a fresh index (0, 1, 2, ...).
    """
    # A1: your code goes here
    raise NotImplementedError("A1")


def mae(actual, predicted):
    """Mean absolute error, in euros.

    Average of |actual - predicted|. Return a float.
    """
    # A2: your code goes here
    raise NotImplementedError("A2")


def mape(actual, predicted):
    """Mean absolute percentage error, in percent.

    Drop rows where actual is 0 (you cannot divide by 0).
    Average of |actual - predicted| / actual, times 100. Return a float.
    """
    # A3: your code goes here
    raise NotImplementedError("A3")


def rmspe(actual, predicted):
    """Root mean square percentage error, in percent. The client's metric.

    Drop rows where actual is 0.
    For each row: error = (actual - predicted) / actual.
    Square each error, take the average, take the square root, times 100. Return a float.
    """
    # A4: your code goes here
    raise NotImplementedError("A4")


def baseline_last_week(history, rows):
    """Baseline 1: "same day last week".

    For each row in rows, find the Sales of the same Store exactly 7 days
    before the row's Date, looked up in history.
    If history has no such day, the value is NaN.
    Return a pandas Series with the same index as rows.
    """
    # A5: your code goes here
    raise NotImplementedError("A5")


def baseline_store_weekday(train, rows):
    """Baseline 2: "store and weekday average".

    For each row in rows, the mean Sales of the same Store on the same
    DayOfWeek, over all of train.
    Return a pandas Series with the same index as rows.
    """
    # A6: your code goes here
    raise NotImplementedError("A6")
