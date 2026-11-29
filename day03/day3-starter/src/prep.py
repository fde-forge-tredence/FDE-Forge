"""prep.py: turn the two raw Rossmann files into one curated store-day table.

You fill in one function per step, S1 to S6, with Copilot's help.
After each step, run that step's tests:  python -m pytest -q -k s1
Do not edit tests/ or data/raw/. They are UAT-locked.
"""

from __future__ import annotations

import logging
import sqlite3  # noqa: F401  (you use it in S6)
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class DataQualityError(ValueError):
    """The data breaks a rule that must always be true."""


# S1 · Stage 1 LOAD · YOU WRITE THIS FUNCTION ----------------------------------
def load_raw(train_path: Path, store_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read train_sample.csv and store_sample.csv.

    - Date must become a real date (parse_dates).
    - StateHoliday must stay text (dtype str), because the real file mixes 0, "0", "a".
    - Log how many rows each file has.
    Return (train, store).
    """
    raise NotImplementedError("S1")


# S2 · Stage 2 CLEAN · YOU WRITE THIS FUNCTION ---------------------------------
def remove_duplicate_days(train: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Keep one row per (Store, Date). Keep the first copy.

    Do not change the input table. Log a warning if any rows were removed.
    Return (new_table, number_of_rows_removed).
    """
    raise NotImplementedError("S2")


# S3 · Stage 3 JOIN · YOU WRITE THIS FUNCTION ----------------------------------
def join_store(train: pd.DataFrame, store: pd.DataFrame) -> pd.DataFrame:
    """Add the store columns to every daily row (left join on Store).

    Many daily rows match one store row, so use validate="many_to_one".
    Raise DataQualityError if the row count changes,
    or if any daily row has no matching store (StoreType is blank).
    """
    raise NotImplementedError("S3")


# S4 · Stage 4 ADD FEATURES · YOU WRITE THIS FUNCTION --------------------------
def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with three new columns.

    - is_valid_sales_day: 1 if Open == 1 and Sales > 0, else 0.
    - competition_open_months: months from CompetitionOpenSince(Year, Month) to Date.
      Negative becomes 0. Blank stays blank (NaN).
    - competition_missing: 1 if CompetitionDistance is blank, else 0.
    """
    raise NotImplementedError("S4")


# S5 · Stage 5 VALIDATE · YOU WRITE THIS FUNCTION ------------------------------
def check_quality(df: pd.DataFrame) -> list[str]:
    """Check the rules. Stop rules raise DataQualityError. Warn rules return text.

    Stop: duplicate (Store, Date) rows; Sales < 0; Open == 0 but Sales > 0.
    Warn: Open == 1 but Sales == 0  ->  "<count> open days with zero sales".
    Log each warning. Return the list of warnings (empty list if none).
    """
    raise NotImplementedError("S5")


# S6 · Stage 6 SAVE · YOU WRITE THIS FUNCTION ----------------------------------
def save_to_sqlite(df: pd.DataFrame, db_path: Path) -> int:
    """Write table store_day to SQLite, replacing any old copy.

    Columns: Store, Date (text YYYY-MM-DD), Sales, Open, Promo, StoreType,
    is_valid_sales_day, competition_open_months, competition_missing.
    PRIMARY KEY (Store, Date), so a duplicate store-day can never be inserted.
    Use sqlite3 (built into Python, nothing to install).
    Return the number of rows written.
    """
    raise NotImplementedError("S6")


# Already done for you ---------------------------------------------------------
def run(train_path: Path, store_path: Path, db_path: Path) -> int:
    """S1 to S6 in order."""
    train, store = load_raw(train_path, store_path)
    train, _ = remove_duplicate_days(train)
    table = add_features(join_store(train, store))
    check_quality(table)
    return save_to_sqlite(table, db_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    raw = Path("data/raw")
    run(raw / "train_sample.csv", raw / "store_sample.csv", Path("data/curated/rossmann.db"))
