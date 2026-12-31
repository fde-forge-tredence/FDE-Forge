"""Day 21, Challenge A: acceptance tests for t2s/model.py and the three A5 queries. Given: do not edit."""
import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from t2s.model import DAY_COLUMNS, STORE_COLUMNS, build_db, check_model, make_store_days, make_stores, read_raw


@pytest.fixture(scope="module")
def raw():
    return read_raw()


@pytest.fixture(scope="module")
def stores(raw):
    return make_stores(raw[1])


@pytest.fixture(scope="module")
def days(raw, stores):
    return make_store_days(raw[0], stores)


@pytest.fixture(scope="module")
def db(tmp_path_factory, stores, days):
    path = tmp_path_factory.mktemp("db") / "rossmann.db"
    counts = build_db(path, stores, days)
    return path, counts


def row(df, store):
    return df[df["Store"] == store].iloc[0]


# ---------- A1 make_stores ----------

def test_a1_one_row_per_store_in_order(stores):
    assert list(stores.columns) == STORE_COLUMNS
    assert len(stores) == 62 and stores["Store"].is_unique
    assert stores["Store"].tolist() == sorted(stores["Store"].tolist())


def test_a1_competition_since_is_year_month_text(stores):
    assert row(stores, 1)["CompetitionSince"] == "2008-09"
    assert row(stores, 947)["CompetitionSince"] == "2014-03"
    assert pd.isna(row(stores, 26)["CompetitionSince"])          # month and year not known


def test_a1_year_1900_is_a_placeholder_not_a_date(raw, stores):
    store_raw = raw[1]
    placeholder = int(store_raw.loc[store_raw["CompetitionOpenSinceYear"] == 1900, "Store"].iloc[0])
    assert pd.isna(row(stores, placeholder)["CompetitionSince"])


def test_a1_promo2_since_is_year_week_text(stores):
    assert row(stores, 40)["Promo2Since"] == "2009-W45"
    assert row(stores, 947)["Promo2Since"] == "2010-W13"
    assert pd.isna(row(stores, 1)["Promo2Since"]) and pd.isna(row(stores, 1)["PromoInterval"])


# ---------- A2 make_store_days ----------

def test_a2_every_row_kept_open_and_closed(days):
    assert list(days.columns) == DAY_COLUMNS
    assert len(days) == 56748
    assert not days.duplicated(["Store", "Date"]).any()
    assert set(days["Open"]) == {0, 1}


def test_a2_dates_and_holidays_are_text(days):
    assert days["Date"].min() == "2013-01-01" and days["Date"].max() == "2015-07-31"
    assert set(days["StateHoliday"]) == {"0", "a", "b", "c"}


def test_a2_competitor_open_by_month(days):
    s947 = days[days["Store"] == 947].set_index("Date")["CompetitorOpen"]
    assert s947["2014-02-28"] == 0
    assert s947["2014-03-01"] == 1          # opened in March 2014: the whole of March counts as open
    assert s947["2015-07-31"] == 1
    assert days.loc[days["Store"] == 26, "CompetitorOpen"].isna().all()   # opening month not known
    assert days["CompetitorOpen"].isna().sum() == 21688


# ---------- A3 build_db ----------

def test_a3_counts(db):
    _, counts = db
    assert counts == {"stores": 62, "store_days": 56748, "open_days": 48115}


def test_a3_tables_view_and_index(db):
    path, _ = db
    conn = sqlite3.connect(path)
    kinds = dict(conn.execute("SELECT name, type FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall())
    assert kinds["stores"] == "table" and kinds["store_days"] == "table" and kinds["open_days"] == "view"
    assert [c[1] for c in conn.execute("PRAGMA table_info(store_days)")] == DAY_COLUMNS
    assert [c[1] for c in conn.execute("PRAGMA table_info(stores)")] == STORE_COLUMNS
    assert any("Date" in [i[2] for i in conn.execute(f"PRAGMA index_info('{ix[1]}')")]
               for ix in conn.execute("PRAGMA index_list(store_days)"))


def test_a3_the_grain_is_enforced(db):
    path, _ = db
    conn = sqlite3.connect(path)
    pk = {c[1]: c[5] for c in conn.execute("PRAGMA table_info(store_days)")}
    assert pk["Store"] > 0 and pk["Date"] > 0
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO store_days (Store, Date, DayOfWeek, Open, Sales, Customers, Promo, StateHoliday, SchoolHoliday)"
                     " VALUES (1, '2015-07-31', 5, 1, 1, 1, 0, '0', 0)")
    fk = conn.execute("PRAGMA foreign_key_list(store_days)").fetchall()
    assert fk and fk[0][2] == "stores"
    conn.close()


def test_a3_open_days_follows_the_kpi_rule(db):
    path, _ = db
    conn = sqlite3.connect(path)
    assert conn.execute("SELECT COUNT(*) FROM open_days WHERE Open <> 1 OR Sales <= 0").fetchone()[0] == 0
    assert conn.execute("SELECT ROUND(AVG(Sales), 2) FROM open_days WHERE Store = 1 AND Date LIKE '2015-07%'").fetchone()[0] == 4491.33
    assert conn.execute("SELECT typeof(Date), typeof(StateHoliday) FROM store_days LIMIT 1").fetchone() == ("text", "text")
    conn.close()


def test_a3_rebuild_starts_clean(db, stores, days):
    path, _ = db
    assert build_db(path, stores, days)["store_days"] == 56748


# ---------- A4 check_model ----------

def test_a4_clean_database(db):
    conn = sqlite3.connect(db[0])
    assert check_model(conn) == []
    conn.close()


def test_a4_finds_every_planted_problem():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE stores (Store INTEGER);
        CREATE TABLE store_days (Store INTEGER, Date TEXT, Open INTEGER, Sales INTEGER);
        INSERT INTO stores VALUES (1);
        INSERT INTO store_days VALUES (1, '2015-07-01', 1, 100), (1, '2015-07-01', 1, 100),
            (2, '2015-07-02', 1, 50), (1, '2015-7-3', 1, 10), (1, '2015-07-04', 0, 30), (1, '2015-07-05', 1, -5);
    """)
    assert check_model(conn) == ["duplicate store-days: 1", "store-days with unknown store: 1",
                                 "dates not YYYY-MM-DD: 1", "sales on closed days: 1", "negative sales: 1"]


# ---------- A5 three queries written by hand ----------

def run_file(path, name):
    conn = sqlite3.connect(path)
    try:
        return conn.execute(Path(f"sql/day21/{name}.sql").read_text(encoding="utf-8")).fetchall()
    finally:
        conn.close()


@pytest.fixture(scope="module")
def kept(raw):
    train, store = raw
    k = train[(train["Open"] == 1) & (train["Sales"] > 0)].merge(store, on="Store")
    return k


def test_a5_type_sales(db, kept):
    k = kept[kept["Date"].str.startswith("2015")]
    want = [(t, round(g["Sales"].mean(), 2), len(g)) for t, g in k.groupby("StoreType")]
    assert run_file(db[0], "a5_type_sales") == want


def test_a5_promo_month(db, kept):
    k = kept[kept["Date"].str.startswith("2015")].assign(month=lambda d: d["Date"].str[:7])
    want = [(m, round(g.loc[g["Promo"] == 1, "Sales"].mean(), 2), round(g.loc[g["Promo"] == 0, "Sales"].mean(), 2))
            for m, g in k.groupby("month")]
    assert run_file(db[0], "a5_promo_month") == want


def test_a5_holidays(db, kept):
    want = [(h, round(g["Sales"].mean(), 2), len(g)) for h, g in kept.groupby("StateHoliday")]
    assert run_file(db[0], "a5_holidays") == want
