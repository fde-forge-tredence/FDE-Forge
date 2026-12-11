"""Day 11: run the team's SQL files on the store data. Written by the data team. No docstrings yet."""
import sqlite3
from pathlib import Path

import pandas as pd

from src.dashboard_data import load_kept

SQL_DIR = Path(__file__).parent.parent / "sql"
COLUMNS = ["Store", "Date", "DayOfWeek", "Sales", "Customers", "Promo",
           "StateHoliday", "SchoolHoliday", "StoreType", "Assortment"]


def connect_kept(df: pd.DataFrame | None = None) -> sqlite3.Connection:
    df = load_kept() if df is None else df
    table = df[COLUMNS].copy()
    table["Date"] = table["Date"].dt.strftime("%Y-%m-%d")
    conn = sqlite3.connect(":memory:")
    table.to_sql("store_days", conn, index=False)
    return conn


def run_query(name: str, params: dict, conn: sqlite3.Connection) -> pd.DataFrame:
    sql = (SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")
    return pd.read_sql_query(sql, conn, params=params)
