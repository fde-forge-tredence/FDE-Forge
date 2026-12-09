"""Day 9 challenge: remember what the manager thought of each answer.

One line per click in results/feedback.jsonl (JSON Lines: one JSON object per line).
Run:  python -m app.feedback      prints the summary
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

FEEDBACK_PATH = Path(__file__).parent.parent / "results" / "feedback.jsonl"
COLUMNS = ["time", "question", "answer", "rating"]


def log_feedback(question: str, answer: str, rating: str, path: Path = FEEDBACK_PATH) -> dict:
    """F1. Add one feedback line to the file and return it as a dict.

    - rating must be "up" or "down". Anything else: raise ValueError.
    - The dict has exactly the keys in COLUMNS. time = now, as text "YYYY-MM-DD HH:MM:SS".
    - Append one line (json.dumps of the dict) to path. Create the folder and file if missing.
      Never overwrite lines already there.
    """
    raise NotImplementedError("F1: replace this line with your code")


def load_feedback(path: Path = FEEDBACK_PATH) -> pd.DataFrame:
    """F2. Read the file into a table with the columns in COLUMNS.

    If the file does not exist, return an empty table with those columns.
    Skip blank lines.
    """
    raise NotImplementedError("F2: replace this line with your code")


def feedback_summary(table: pd.DataFrame) -> dict:
    """F3. Numbers for the dashboard tile.

    Return {"Answers rated": n, "Helpful": ups, "Not helpful": downs, "Helpful %": pct}
    n, ups, downs are int. pct = ups / n x 100 rounded to whole number (int), or None if n is 0.
    """
    raise NotImplementedError("F3: replace this line with your code")


def main() -> None:
    """Given. Print the summary and the last 5 lines."""
    table = load_feedback()
    print(feedback_summary(table))
    print(table.tail(5)[["rating", "question"]].to_string(index=False) if len(table) else "(no feedback yet)")


if __name__ == "__main__":
    main()
