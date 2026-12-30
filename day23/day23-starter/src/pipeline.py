"""Given: joins the steps together. You do not change this file."""
from src.data import CUTOFF, load_sales, load_stores, open_days
from src.evaluate import time_split
from src.features import add_calendar, add_lag, add_rolling_mean

GUIDED_FEATURES = ["Store", "DayOfWeek", "Month", "Day", "WeekOfYear", "lag_7", "roll_28"]


def build_features(rows, history, stores=None):
    """Calendar, lag_7 and roll_28 for every row. With stores, the business features too."""
    rows = add_calendar(rows)
    rows = add_lag(rows, history, 7)
    rows = add_rolling_mean(rows, history, window=28, gap=7)
    if stores is not None:
        from src.business import add_business_features
        rows = add_business_features(rows, stores)
    return rows


def train_valid(with_business=False):
    """Open days with features, split at CUTOFF. Returns (train, valid)."""
    history = open_days(load_sales())
    stores = load_stores() if with_business else None
    rows = build_features(history, history, stores)
    return time_split(rows, CUTOFF)
