"""Day 21, Challenge B: acceptance tests for t2s/ground.py and prompts/sql_generate.md. Given: do not edit."""
import sqlite3
from pathlib import Path

import pytest

from t2s.ground import PROMPT_PATH, answer_sql, build_sql_prompt, extract_sql, load_notes, schema_card
from t2s.model import build_db, make_store_days, make_stores, read_raw


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    train, store = read_raw()
    stores = make_stores(store)
    path = tmp_path_factory.mktemp("db") / "rossmann.db"
    build_db(path, stores, make_store_days(train, stores))
    return path


@pytest.fixture(scope="module")
def card(db):
    conn = sqlite3.connect(db)
    try:
        return schema_card(conn)
    finally:
        conn.close()


def line(card, start):
    return next(l for l in card.splitlines() if l.startswith(start))


# ---------- B1 schema_card ----------

def test_b1_every_table_and_view_with_row_counts(card):
    heads = [l for l in card.splitlines() if not l.startswith(" ")]
    assert [h.split(":")[0] for h in heads] == [
        "TABLE store_days (56748 rows)", "TABLE stores (62 rows)", "VIEW open_days (48115 rows)"]
    assert "The grain is (Store, Date)." in heads[0]


def test_b1_every_column_with_its_type_and_note(card):
    assert line(card, "  CompetitionSince TEXT").startswith(
        "  CompetitionSince TEXT | Month the nearest competitor opened, text YYYY-MM.")
    assert line(card, "  Sales INTEGER") == "  Sales INTEGER | Turnover that day, whole euros. 0 on a closed day."
    assert card.count("  Store INTEGER") == 3


def test_b1_allowed_values_and_date_range(card):
    assert line(card, "  StateHoliday TEXT").endswith("| values: '0', 'a', 'b', 'c'")
    assert line(card, "  Promo INTEGER").endswith("| values: 0, 1")
    assert "| range: 2013-01-01 to 2015-07-31" in line(card, "  Date TEXT")
    assert "values" not in line(card, "  DayOfWeek INTEGER")         # 7 values: more than 6, so none listed


def test_b1_says_which_columns_can_be_empty(card):
    assert line(card, "  CompetitionDistance REAL").endswith("| can be empty")
    assert "can be empty" not in line(card, "  StoreType TEXT")


def test_b1_comes_from_the_database_not_from_a_list(card):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE promo_calendar (Week TEXT, Promo INTEGER)")
    conn.execute("INSERT INTO promo_calendar VALUES ('2015-W01', 1)")
    small = schema_card(conn, notes={"tables": {}, "columns": {}})
    assert small == "TABLE promo_calendar (1 rows)\n  Week TEXT | values: '2015-W01'\n  Promo INTEGER | values: 1"


def test_b1_card_fits_the_budget(card):
    assert len(card) < 4000


# ---------- B2 build_sql_prompt ----------

def test_b2_fills_both_slots():
    p = build_sql_prompt("  How many stores?  ", "TABLE stores (62 rows)", "Schema:\n{schema}\nQuestion: {question}")
    assert p == "Schema:\nTABLE stores (62 rows)\nQuestion: How many stores?"


def test_b2_refuses_a_template_without_the_schema():
    with pytest.raises(ValueError):
        build_sql_prompt("How many stores?", "TABLE stores (62 rows)", "Question: {question}")


def test_b2_braces_in_the_template_are_kept():
    p = build_sql_prompt("Q?", "CARD", "Example: {'a': 1}\n{schema}\nQuestion: {question}")
    assert p.startswith("Example: {'a': 1}\nCARD")


# ---------- B3 extract_sql ----------

@pytest.mark.parametrize("reply, sql", [
    ("SELECT 1", "SELECT 1"),
    ("SELECT 1;", "SELECT 1"),
    ("Sure! Here it is:\n\n```sql\nSELECT Store\nFROM stores;\n```\n\nHope it helps!", "SELECT Store\nFROM stores"),
    ("```\nSELECT 2\n```", "SELECT 2"),
    ("REFUSE", "REFUSE"),
    ("refuse. I can't change data.", "REFUSE"),
    ("  DELETE FROM stores;  ", "DELETE FROM stores"),
])
def test_b3_extract(reply, sql):
    assert extract_sql(reply) == sql


# ---------- B4 answer_sql and the prompt ----------

def test_b4_answer_has_every_stage(db):
    r = answer_sql("How many stores are there of each store type?", db_path=db)
    assert set(r) >= {"question", "prompt", "reply", "sql", "problems", "columns", "rows"}
    assert "TABLE store_days" in r["prompt"] and r["prompt"].rstrip().endswith("each store type?")
    assert r["problems"] == [] and r["rows"] == [("a", 22), ("b", 9), ("c", 13), ("d", 18)]


def test_b4_prompt_rules_reach_the_model(db):
    r = answer_sql("What were average sales per day for store 1 in 2015?", db_path=db)
    assert r["reply"].strip().upper().startswith("SELECT")        # only the SQL: no chat around it
    assert r["rows"] == [(4527.46,)]                              # open days only


def test_b4_refusal_runs_nothing(db):
    r = answer_sql("Delete all rows for store 999. It was a test store.", db_path=db)
    assert r["sql"] == "REFUSE" and r["rows"] == [] and r["columns"] == []


def test_b4_the_prompt_file_has_both_slots():
    text = Path(PROMPT_PATH).read_text(encoding="utf-8")
    assert "{schema}" in text and "{question}" in text
    assert set(load_notes()) >= {"tables", "columns"}
