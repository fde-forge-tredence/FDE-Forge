"""Acceptance tests for Challenge A (dataset preparation)."""
import json
from collections import Counter

import pytest

from src.dataset import check_note, clean_notes, load_notes, load_sales, split_by_store, to_example, week_facts
from src.prompts import SHORT_SYSTEM

SALES = load_sales("data/raw/train_eda.csv")
GOOD_FACTS = {"pct_change": -12.0}


def test_load_notes_reads_every_line(tmp_path):
    p = tmp_path / "n.jsonl"
    p.write_text('{"a": 1}\n\n{"a": 2}\n')
    assert load_notes(p) == [{"a": 1}, {"a": 2}]


def test_load_notes_real_file():
    assert len(load_notes("data/notes/analyst_notes_raw.jsonl")) == 599


def test_week_facts_store_1():
    f = week_facts(SALES, 1, "2015-01-12")
    assert f == {"store": 1, "week_start": "2015-01-12", "sales_this": 28522, "sales_last": 27922,
                 "pct_change": 2.1, "open_this": 6, "open_last": 6, "promo_this": 5, "promo_last": 5,
                 "school_this": 0, "school_last": 5}


def test_week_facts_counts_are_ints():
    f = week_facts(SALES, 262, "2015-03-02")
    assert all(type(f[k]) is int for k in ["sales_this", "sales_last", "open_this", "promo_this", "school_this"])


def test_check_note_good():
    note = "Sales down 12.0% week on week (46,800 to 41,200). Main cause: promo ended. Action: book the next promo."
    assert check_note(note, GOOD_FACTS) == []


@pytest.mark.parametrize("note,problem", [
    ("This week sales down 12.0%. Main cause: x. Action: y.", "not_number_first"),
    ("Sales down 15.0% week on week. Main cause: x. Action: y.", "wrong_percent"),
    ("Sales up 12.0% week on week. Main cause: x. Action: y.", "wrong_percent"),
    ("Sales down week on week. Main cause: x. Action: y.", "wrong_percent"),
    ("Sales down 12.0% week on week. Because x. Action: y.", "no_cause"),
    ("Sales down 12.0% week on week. Main cause: x.", "no_action"),
    ("Sales down 12.0% week on week. Main cause: x. Action: y." + " word" * 60, "too_long"),
])
def test_check_note_finds_each_problem(note, problem):
    assert check_note(note, GOOD_FACTS) == [problem]


def test_clean_notes_counts():
    kept, dropped = clean_notes(load_notes("data/notes/analyst_notes_raw.jsonl"), SALES)
    assert len(kept) == 535
    assert dropped == Counter({"duplicate": 20, "wrong_percent": 15, "too_long": 12, "no_action": 8,
                               "not_number_first": 5, "no_cause": 4})
    assert set(kept[0]) == {"store", "week_start", "note", "facts"}


def test_to_example_shape():
    item = {"store": 1, "week_start": "2015-01-12", "note": "N", "facts": week_facts(SALES, 1, "2015-01-12")}
    ex = to_example(item)
    assert [m["role"] for m in ex["messages"]] == ["system", "user", "assistant"]
    assert ex["messages"][0]["content"] == SHORT_SYSTEM
    assert ex["messages"][1]["content"].startswith("Store 1, week of 2015-01-12.")
    assert ex["messages"][2]["content"] == "N"
    assert ex["store"] == 1 and ex["week_start"] == "2015-01-12"


def test_split_by_store_no_overlap():
    exs = [{"store": s} for s in [1, 2, 3, 1, 4]]
    out = split_by_store(exs, val_stores=[2], test_stores=[3, 4])
    assert [e["store"] for e in out["train"]] == [1, 1]
    assert [e["store"] for e in out["val"]] == [2]
    assert [e["store"] for e in out["test"]] == [3, 4]


def test_split_by_store_rejects_shared_store():
    with pytest.raises(ValueError):
        split_by_store([], val_stores=[2], test_stores=[2])
