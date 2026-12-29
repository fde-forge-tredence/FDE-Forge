"""Challenge A: turn the client's past analyst notes into a clean training set."""
import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

from src.prompts import SHORT_SYSTEM, user_prompt

MAX_WORDS = 60
PROBLEM_ORDER = ["not_number_first", "wrong_percent", "no_cause", "no_action", "too_long"]


def load_sales(path) -> pd.DataFrame:
    """Read the daily sales file. Given."""
    return pd.read_csv(path, parse_dates=["Date"], dtype={"StateHoliday": str})


def write_jsonl(rows: list[dict], path) -> None:
    """Write one JSON object per line. Given."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


def load_notes(path) -> list[dict]:
    """A1. Read a JSONL file (one JSON object per line) and return a list of dicts.

    Skip blank lines. Keep the order of the file.
    """
    # Your code goes here.
    raise NotImplementedError("A1")


def week_facts(sales: pd.DataFrame, store: int, week_start: str) -> dict:
    """A2. Return the facts for one store and one week.

    week_start is a Monday, as text 'YYYY-MM-DD'. "This week" is week_start to week_start + 6 days.
    "Last week" is the 7 days before week_start.
    Return a dict with these keys:
      store, week_start (as given), sales_this, sales_last (int sums of Sales),
      pct_change = (sales_this - sales_last) / sales_last * 100, rounded to 1 decimal place,
      open_this, open_last (days with Open == 1),
      promo_this, promo_last (days with Open == 1 and Promo == 1),
      school_this, school_last (days with SchoolHoliday == 1).
    All counts are plain Python ints.
    """
    # Your code goes here.
    raise NotImplementedError("A2")


def check_note(note: str, facts: dict) -> list[str]:
    """A3. Return the style problems in one note, using the names in PROBLEM_ORDER, in that order.

    not_number_first: the note does not start with "Sales up" or "Sales down".
    wrong_percent:    the first number followed by % is missing, or differs from abs(pct_change)
                      by more than 0.05, or the direction word (up/down) does not match the sign
                      of pct_change (0.0 counts as up).
    no_cause:         "Main cause:" is not in the note.
    no_action:        "Action:" is not in the note.
    too_long:         more than MAX_WORDS words (split on spaces).
    Return [] for a good note.
    """
    # Your code goes here.
    raise NotImplementedError("A3")


def clean_notes(notes: list[dict], sales: pd.DataFrame) -> tuple[list[dict], Counter]:
    """A4. Keep only good notes. Return (kept, dropped).

    Go through notes in order. Each note dict has store, week_start and note.
    - Drop a note if an earlier note had the same store, week_start and note text. Count it as "duplicate".
    - Otherwise work out its facts with week_facts and its problems with check_note.
      If it has problems, drop it and count only its FIRST problem.
    - Kept items are dicts: {"store", "week_start", "note", "facts"}.
    dropped is a collections.Counter of reasons.
    """
    # Your code goes here.
    raise NotImplementedError("A4")


def to_example(item: dict) -> dict:
    """A5. Turn one kept item into one chat training example.

    Return {"store": ..., "week_start": ..., "messages": [system, user, assistant]} where
    system content is SHORT_SYSTEM, user content is user_prompt(item["facts"]),
    assistant content is item["note"]. Each message is {"role": ..., "content": ...}.
    """
    # Your code goes here.
    raise NotImplementedError("A5")


def split_by_store(examples: list[dict], val_stores: list[int], test_stores: list[int]) -> dict:
    """A6. Split examples into {"train": [...], "val": [...], "test": [...]} by store.

    An example goes to val if its store is in val_stores, to test if in test_stores,
    otherwise to train. Keep the input order inside each part.
    Raise ValueError if a store is in both val_stores and test_stores.
    """
    # Your code goes here.
    raise NotImplementedError("A6")
