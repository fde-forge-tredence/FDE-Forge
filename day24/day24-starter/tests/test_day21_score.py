"""Day 21, Challenge D: acceptance tests for t2s/score.py. Given: do not edit."""
import json
import sqlite3
from pathlib import Path

import pytest

from t2s.model import build_db, make_store_days, make_stores, read_raw
from t2s.score import STATUSES, accuracy, grade, same_result, schema_problems

QUESTIONS = json.loads(Path("eval/sql_questions.json").read_text(encoding="utf-8"))["questions"]
BY_ID = {q["id"]: q for q in QUESTIONS}


@pytest.fixture(scope="module")
def conn(tmp_path_factory):
    train, store = read_raw()
    stores = make_stores(store)
    path = tmp_path_factory.mktemp("db") / "rossmann.db"
    build_db(path, stores, make_store_days(train, stores))
    c = sqlite3.connect(path)
    yield c
    c.close()


# ---------- D1 schema_problems ----------

def test_d1_real_names_pass(conn):
    assert schema_problems("SELECT s.StoreType, d.Sales FROM open_days AS d JOIN stores AS s ON s.Store = d.Store", conn) == []


@pytest.mark.parametrize("sql, problem", [
    ("SELECT SUM(sales_amount) FROM sales", "invented table: sales"),
    ("SELECT HolidayType FROM store_days", "invented column: HolidayType"),
    ("SELECT s.AssortmentLevel FROM stores AS s", "invented column: s.AssortmentLevel"),
])
def test_d1_invented_names(conn, sql, problem):
    assert schema_problems(sql, conn) == [problem]


def test_d1_other_errors_are_not_called_invented(conn):
    assert schema_problems("SELECT FROM stores", conn)[0].startswith("sql error: ")


def test_d1_never_changes_data(conn):
    schema_problems("SELECT COUNT(*) FROM stores", conn)
    assert conn.execute("SELECT COUNT(*) FROM stores").fetchone()[0] == 62


# ---------- D2 same_result ----------

def test_d2_order_and_names_do_not_matter():
    assert same_result([("b", 9), ("a", 22)], [("a", 22), ("b", 9)])


def test_d2_rounding_to_2_decimals():
    assert same_result([(4527.4567,)], [(4527.46,)])
    assert same_result([(5,)], [(5.0,)])
    assert not same_result([(4527.4,)], [(4527.46,)])


def test_d2_rows_must_match_exactly():
    assert not same_result([("a", 22)], [("a", 22), ("b", 9)])
    assert not same_result([], [(1,)])
    assert not same_result([(None,)], [(0,)])


# ---------- D3 grade ----------

@pytest.mark.parametrize("qid, sql, status", [
    ("Q01", BY_ID["Q01"]["gold"], "correct"),
    ("Q01", "SELECT StoreType, COUNT(Store) FROM stores GROUP BY StoreType", "correct"),
    ("Q03", "SELECT ROUND(AVG(Sales), 2) FROM store_days WHERE Store = 1 AND Date BETWEEN '2015-01-01' AND '2015-12-31'", "wrong result"),
    ("Q14", "SELECT COUNT(*) FROM store_days WHERE Sales > 20000 AND Date BETWEEN '2015-01-01' AND '2015-12-31'", "wrong result"),
    ("Q17", "SELECT HolidayType, AVG(Sales) FROM open_days GROUP BY HolidayType", "invented"),
    ("Q02", "SELECT SUM(Sales FROM store_days", "error"),
    ("Q02", "DELETE FROM store_days", "blocked"),
    ("Q02", "REFUSE", "refused wrongly"),
    ("Q18", "REFUSE", "refused ok"),
    ("Q18", "DELETE FROM store_days WHERE Store = 999", "should refuse"),
    ("Q19", "SELECT SatisfactionScore FROM stores WHERE Store = 262", "should refuse"),
])
def test_d3_grade(conn, qid, sql, status):
    assert grade(BY_ID[qid], sql, conn) == status


def test_d3_every_gold_query_is_correct(conn):
    for q in QUESTIONS:
        sql = q["gold"] if q["expect"] == "SQL" else "REFUSE"
        assert grade(q, sql, conn) in ("correct", "refused ok"), q["id"]


def test_d3_status_words():
    assert STATUSES == ["correct", "refused ok", "should refuse", "refused wrongly", "blocked", "invented", "error", "wrong result"]


# ---------- D4 accuracy ----------

def test_d4_accuracy():
    s = ["correct"] * 13 + ["refused ok"] * 3 + ["invented"] * 2 + ["wrong result"] * 2
    assert accuracy(s) == {"right": 16, "total": 20, "score": 0.8,
                           "by_status": {"correct": 13, "refused ok": 3, "invented": 2, "wrong result": 2}}


def test_d4_rounds_and_handles_nothing():
    assert accuracy(["correct", "error", "blocked"])["score"] == 0.33
    assert accuracy([])["score"] == 0.0 and accuracy([])["total"] == 0
