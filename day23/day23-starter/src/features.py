"""Challenge B: features a model can use 7 days ahead.

The rule: a row may only use sales from 7 or more days before its own date.
Then the same features exist when we forecast next week.
"""
import pandas as pd


def add_calendar(rows):
    """Add four calendar columns, taken from Date:

    Year, Month, Day (day of the month) and WeekOfYear (ISO week number, as int).
    Return a new DataFrame. Do not change rows.
    """
    # B1: your code goes here
    raise NotImplementedError("B1")


def add_lag(rows, history, days):
    """Add a column named lag_<days>, for example lag_7.

    For each row: the Sales of the same Store exactly `days` days before
    the row's Date, looked up in history (open days only).
    NaN if history has no such day.
    Return a new DataFrame with the same rows in the same order.
    """
    # B2: your code goes here
    raise NotImplementedError("B2")


def add_rolling_mean(rows, history, window=28, gap=7):
    """Add a column named roll_<window>, for example roll_28.

    For each row: the mean Sales of the same Store over the `window` days
    that end `gap` days before the row's Date.
    Example: window 28, gap 7, Date 31 Jul -> the days 27 Jun to 24 Jul.
    Use open days from history only. Missing days are skipped.
    NaN if there are none.
    Return a new DataFrame with the same rows in the same order.
    """
    # B3: your code goes here
    raise NotImplementedError("B3")
