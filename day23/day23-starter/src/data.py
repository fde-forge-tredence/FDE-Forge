"""Load the Rossmann sample data. Given: you do not change this file."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"

# Last day of the training data. Validation = 20 Jun to 31 Jul 2015 (6 weeks).
CUTOFF = "2015-06-19"


def load_sales(path=RAW / "train.csv"):
    """All store-days for 62 stores, 1 Jan 2013 to 31 Jul 2015, sorted by store and date."""
    df = pd.read_csv(path, dtype={"StateHoliday": str}, parse_dates=["Date"])
    return df.sort_values(["Store", "Date"]).reset_index(drop=True)


def load_stores(path=RAW / "store.csv"):
    """One row per store: type, assortment, competition and Promo2 details."""
    return pd.read_csv(path)


def load_next_week(path=RAW / "next_week.csv"):
    """The client's plan for 1 to 7 Aug 2015: open days, promo days, holidays. No sales yet."""
    df = pd.read_csv(path, dtype={"StateHoliday": str}, parse_dates=["Date"])
    return df.sort_values(["Store", "Date"]).reset_index(drop=True)


def open_days(df):
    """Keep only days the store was open and sold something. Closed days are not forecast."""
    return df[(df["Open"] == 1) & (df["Sales"] > 0)].reset_index(drop=True)
