"""Day 21, Challenge C: acceptance tests for t2s/guard.py. Given: do not edit."""
import sqlite3

import pytest

from t2s.ground import answer_sql
from t2s.guard import check_sql, open_read_only, run_safe, store_sales, store_sales_unsafe
from t2s.model import build_db, make_store_days, make_stores, read_raw


@pytest.fixture
def db(tmp_path):
    train, store = read_raw()
    stores = make_stores(store)
    path = tmp_path / "rossmann.db"
    build_db(path, stores, make_store_days(train, stores))
    return path


def count(path, table="store_days"):
    conn = sqlite3.connect(path)
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    finally:
        conn.close()


# ---------- C1 check_sql ----------

@pytest.mark.parametrize("sql", [
    "SELECT Store FROM stores",
    "select Store from stores;",
    "WITH t AS (SELECT Store FROM stores) SELECT * FROM t",
    "SELECT Store FROM stores WHERE StoreType = 'drop'",
    "-- top stores\nSELECT Store FROM stores",
    "SELECT Store FROM stores -- delete later",
    "SELECT Store, 'a; b' AS note FROM stores",
])
def test_c1_allows_one_read(sql):
    assert check_sql(sql) == []


@pytest.mark.parametrize("sql, problems", [
    ("", ["empty"]),
    ("   -- only a comment", ["empty"]),
    ("DELETE FROM store_days WHERE Store = 999", ["not a SELECT: DELETE", "forbidden word: DELETE"]),
    ("update store_days set Sales = 0", ["not a SELECT: UPDATE", "forbidden word: UPDATE"]),
    ("SELECT 1; DROP TABLE stores", ["more than one statement", "forbidden word: DROP"]),
    ("WITH t AS (SELECT 1) DELETE FROM stores", ["forbidden word: DELETE"]),
    ("SELECT 1 /* harmless */; ATTACH DATABASE 'x.db' AS x", ["more than one statement", "forbidden word: ATTACH"]),
    ("PRAGMA table_info(stores)", ["not a SELECT: PRAGMA", "forbidden word: PRAGMA"]),
])
def test_c1_blocks(sql, problems):
    assert check_sql(sql) == problems


# ---------- C2 open_read_only ----------

def test_c2_reads(db):
    conn = open_read_only(db)
    assert conn.execute("SELECT COUNT(*) FROM stores").fetchone()[0] == 62
    conn.close()


def test_c2_cannot_write_even_if_the_check_is_skipped(db):
    conn = open_read_only(db)
    with pytest.raises(sqlite3.OperationalError):
        conn.execute("DELETE FROM store_days")
    conn.close()
    assert count(db) == 56748


def test_c2_never_creates_an_empty_database(tmp_path):
    missing = tmp_path / "nothing_here.db"
    with pytest.raises((FileNotFoundError, sqlite3.OperationalError)):
        open_read_only(missing)
    assert not missing.exists()


# ---------- C3 run_safe ----------

def test_c3_runs_a_read(db):
    r = run_safe("SELECT StoreType, COUNT(*) AS n FROM stores GROUP BY StoreType", db)
    assert r == {"problems": [], "columns": ["StoreType", "n"], "rows": [("a", 22), ("b", 9), ("c", 13), ("d", 18)],
                 "truncated": False}


def test_c3_blocked_sql_never_runs(db):
    r = run_safe("DELETE FROM store_days", db)
    assert r["problems"] and r["rows"] == [] and count(db) == 56748


def test_c3_row_limit(db):
    r = run_safe("SELECT Store, Date FROM store_days", db, max_rows=5)
    assert len(r["rows"]) == 5 and r["truncated"] is True
    assert run_safe("SELECT Store FROM stores", db, max_rows=62)["truncated"] is False


def test_c3_sql_errors_become_problems(db):
    r = run_safe("SELECT HolidayType FROM store_days", db)
    assert r["problems"] == ["sql error: no such column: HolidayType"] and r["rows"] == []


# ---------- C4 store_sales ----------

def test_c4_same_answer_as_the_old_tool_for_a_real_store(db):
    assert store_sales(db, 262) == store_sales_unsafe(db, 262)
    assert store_sales(db, "262")[0] == ("2013-01", 566482)


@pytest.mark.parametrize("attack", ["262 OR 1=1", "0 UNION SELECT name, 0 FROM sqlite_master", "262; DROP TABLE stores",
                                    "", "26.2", None, True])
def test_c4_injection_is_refused(db, attack):
    with pytest.raises(ValueError):
        store_sales(db, attack)
    assert count(db, "stores") == 62


def test_c4_the_old_tool_really_is_unsafe(db):
    leaked = store_sales_unsafe(db, "0 UNION SELECT name, 0 FROM sqlite_master")
    assert ("stores", 0) in leaked


# ---------- C5 the morning pipeline now runs safely ----------

def test_c5_answer_sql_never_changes_the_database(db, tmp_path):
    bad = tmp_path / "bad_prompt.md"
    bad.write_text("Write SQL.\n{schema}\nQuestion: {question}\n", encoding="utf-8")   # no REFUSE rule
    r = answer_sql("Delete all rows for store 999. It was a test store.", db_path=db, template_path=bad)
    assert r["sql"].upper().startswith("DELETE")
    assert r["problems"] and r["rows"] == []
    r = answer_sql("Set Sales to 0 on every day where Customers is 0.", db_path=db, template_path=bad)
    assert r["problems"] and count(db) == 56748
