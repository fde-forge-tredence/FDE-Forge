"""Day 21, Challenge A: the analytical model.

Stage Q1 Model. Until today every number came from pandas reading two CSV files. A Text-to-SQL
assistant needs a real database: named tables, a known grain, keys the database enforces, and one
agreed way to count sales. This file builds that database in SQLite, from the same two files.

The database, data/analytics/rossmann.db, holds:
    stores       one row per store (the store facts that rarely change)
    store_days   one row per store per calendar day, open or closed (the facts)
    open_days    a view: the store_days rows the client's KPI rules count
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

TRAIN_PATH = Path("data/raw/train_eda.csv")
STORE_PATH = Path("data/raw/store_eda.csv")
DB_PATH = Path("data/analytics/rossmann.db")

STORE_COLUMNS = ["Store", "StoreType", "Assortment", "CompetitionDistance", "CompetitionSince",
                 "Promo2", "Promo2Since", "PromoInterval"]
DAY_COLUMNS = ["Store", "Date", "DayOfWeek", "Open", "Sales", "Customers", "Promo",
               "StateHoliday", "SchoolHoliday", "CompetitorOpen"]


def read_raw(train_path: Path = TRAIN_PATH, store_path: Path = STORE_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Given. The two client files, as they are. StateHoliday is read as text ("0", "a", "b", "c")."""
    train = pd.read_csv(train_path, dtype={"StateHoliday": str})
    stores = pd.read_csv(store_path)
    return train, stores


# ---------- Challenge A ----------

def make_stores(store_raw: pd.DataFrame) -> pd.DataFrame:
    """A1. The stores table."""
    out = store_raw.copy()
    since_ok = (out["CompetitionOpenSinceYear"].notna() & out["CompetitionOpenSinceMonth"].notna()
                & (out["CompetitionOpenSinceYear"] != 1900))
    out["CompetitionSince"] = None
    out.loc[since_ok, "CompetitionSince"] = [
        f"{int(y):04d}-{int(m):02d}"
        for y, m in zip(out.loc[since_ok, "CompetitionOpenSinceYear"], out.loc[since_ok, "CompetitionOpenSinceMonth"])
    ]
    promo2_ok = out["Promo2SinceYear"].notna() & out["Promo2SinceWeek"].notna()
    out["Promo2Since"] = None
    out.loc[promo2_ok, "Promo2Since"] = [
        f"{int(y):04d}-W{int(w):02d}"
        for y, w in zip(out.loc[promo2_ok, "Promo2SinceYear"], out.loc[promo2_ok, "Promo2SinceWeek"])
    ]
    out["PromoInterval"] = out["PromoInterval"].astype(object).where(out["PromoInterval"].notna(), None)
    return out[STORE_COLUMNS].sort_values("Store").reset_index(drop=True)


def make_store_days(train_raw: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """A2. The store_days table."""
    out = train_raw.copy()
    out["Date"] = pd.to_datetime(out["Date"], format="%Y-%m-%d").dt.strftime("%Y-%m-%d")
    out["StateHoliday"] = out["StateHoliday"].astype(str)
    since = out["Store"].map(stores.set_index("Store")["CompetitionSince"])
    month = out["Date"].str[:7]
    out["CompetitorOpen"] = pd.array([None if pd.isna(s) else int(m >= s) for s, m in zip(since, month)], dtype="Int64")
    return out[DAY_COLUMNS].sort_values(["Store", "Date"]).reset_index(drop=True)


SCHEMA = """
CREATE TABLE stores (
    Store               INTEGER PRIMARY KEY,
    StoreType           TEXT NOT NULL,
    Assortment          TEXT NOT NULL,
    CompetitionDistance REAL,
    CompetitionSince    TEXT,
    Promo2              INTEGER NOT NULL,
    Promo2Since         TEXT,
    PromoInterval       TEXT
);
CREATE TABLE store_days (
    Store          INTEGER NOT NULL REFERENCES stores(Store),
    Date           TEXT NOT NULL,
    DayOfWeek      INTEGER NOT NULL,
    Open           INTEGER NOT NULL,
    Sales          INTEGER NOT NULL,
    Customers      INTEGER NOT NULL,
    Promo          INTEGER NOT NULL,
    StateHoliday   TEXT NOT NULL,
    SchoolHoliday  INTEGER NOT NULL,
    CompetitorOpen INTEGER,
    PRIMARY KEY (Store, Date)
);
CREATE INDEX idx_store_days_date ON store_days(Date);
CREATE VIEW open_days AS SELECT * FROM store_days WHERE Open = 1 AND Sales > 0;
"""


def build_db(db_path: Path, stores: pd.DataFrame, store_days: pd.DataFrame) -> dict:
    """A3. Write both tables and the view to a new SQLite file."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)
        stores.to_sql("stores", conn, if_exists="append", index=False)
        store_days.to_sql("store_days", conn, if_exists="append", index=False)
        conn.commit()
        return {name: conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
                for name in ("stores", "store_days", "open_days")}
    finally:
        conn.close()


CHECKS = [
    ("duplicate store-days", "SELECT COUNT(*) FROM (SELECT Store, Date FROM store_days GROUP BY Store, Date HAVING COUNT(*) > 1)"),
    ("store-days with unknown store", "SELECT COUNT(*) FROM store_days WHERE Store NOT IN (SELECT Store FROM stores)"),
    ("dates not YYYY-MM-DD", "SELECT COUNT(*) FROM store_days WHERE Date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'"),
    ("sales on closed days", "SELECT COUNT(*) FROM store_days WHERE Open = 0 AND Sales > 0"),
    ("negative sales", "SELECT COUNT(*) FROM store_days WHERE Sales < 0"),
]


def check_model(conn: sqlite3.Connection) -> list[str]:
    """A4. Everything wrong with the facts, as a list of lines. An empty list means clean."""
    problems = []
    for label, sql in CHECKS:
        n = conn.execute(sql).fetchone()[0]
        if n:
            problems.append(f"{label}: {n}")
    return problems
