"""Challenge: business features (promo, holiday, competition, store)."""
import pandas as pd

TYPE_CODE = {"a": 0, "b": 1, "c": 2, "d": 3}

# The features your challenge model uses. Choose them yourself.
# Your feature list goes here.
CHALLENGE_FEATURES = ["Store", "DayOfWeek", "Month", "Day", "WeekOfYear", "lag_7", "roll_28"]


def add_business_features(rows, stores):
    """Add business columns. rows already have Year, Month and WeekOfYear.

    Join the store table on Store, then add:
    StateHolidayFlag       1 if StateHoliday is not "0", else 0.
    StoreTypeCode          StoreType a, b, c, d -> 0, 1, 2, 3.
    AssortmentCode         Assortment a, b, c -> 0, 1, 2.
    CompetitionDistance    missing -> 100000 (no competitor near).
    CompetitionOpenMonths  months since the competitor opened:
                           (Year - since year) * 12 + (Month - since month).
                           0 if negative or unknown.
    Promo2Active           1 if Promo2 is 1 and (Year, WeekOfYear) is on or
                           after (Promo2SinceYear, Promo2SinceWeek), else 0.
    Return a new DataFrame with the same rows in the same order.
    """
    # CH1: your code goes here
    raise NotImplementedError("CH1")
