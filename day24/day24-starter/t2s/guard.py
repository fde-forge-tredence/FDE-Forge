"""Day 21, Challenge C: read-only safety and injection.

Stage Q5 Run. A model's SQL is text from outside your code, like a user's input. Before it touches
the database it is checked, and the database itself is opened so that it cannot be changed. Two locks,
because each one alone has holes.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from t2s.model import DB_PATH

FORBIDDEN = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "REPLACE", "ATTACH", "DETACH",
             "PRAGMA", "VACUUM", "REINDEX", "TRUNCATE"]
MAX_ROWS = 200


def store_sales_unsafe(db_path: Path, store) -> list[tuple]:
    """Given. From the client's old report tool. Do not use it. Talk 3 shows why."""
    conn = sqlite3.connect(db_path)
    try:
        sql = f"SELECT substr(Date, 1, 7), SUM(Sales) FROM store_days WHERE Store = {store} GROUP BY 1 ORDER BY 1"
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


# ---------- Challenge C ----------

COMMENTS = re.compile(r"--[^\n]*|/\*.*?(\*/|$)", re.DOTALL)
STRINGS = re.compile(r"'(?:[^']|'')*'")


def check_sql(sql: str) -> list[str]:
    """C1. Every reason this SQL must not run. An empty list means it may run."""
    text = STRINGS.sub("''", sql)
    text = COMMENTS.sub(" ", text).strip()
    if not text:
        return ["empty"]
    problems = []
    parts = [p for p in text.rstrip().rstrip(";").split(";") if p.strip()]
    if len(parts) > 1:
        problems.append("more than one statement")
    first = text.split()[0].upper()
    if first not in ("SELECT", "WITH"):
        problems.append(f"not a SELECT: {first}")
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", text, re.IGNORECASE):
            problems.append(f"forbidden word: {word}")
    return problems


def open_read_only(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """C2. A connection that can read the database and never change it."""
    path = Path(db_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"No database at {db_path}. Build it with: python -m scripts.build_sql_db")
    return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)


def run_safe(sql: str, db_path: Path = DB_PATH, max_rows: int = MAX_ROWS) -> dict:
    """C3. Run one query safely and return what came back."""
    result = {"problems": check_sql(sql), "columns": [], "rows": [], "truncated": False}
    if result["problems"]:
        return result
    conn = open_read_only(db_path)
    try:
        cur = conn.execute(sql)
        rows = cur.fetchmany(max_rows + 1)
        result["columns"] = [d[0] for d in cur.description or []]
        result["rows"] = rows[:max_rows]
        result["truncated"] = len(rows) > max_rows
    except sqlite3.Error as e:
        result["problems"] = [f"sql error: {e}"]
    finally:
        conn.close()
    return result


def store_sales(db_path: Path, store) -> list[tuple]:
    """C4. Monthly sales of one store, safe from injection."""
    if isinstance(store, bool) or not (isinstance(store, int) or (isinstance(store, str) and store.strip().isdigit())):
        raise ValueError("store must be a whole number")
    conn = open_read_only(db_path)
    try:
        sql = "SELECT substr(Date, 1, 7), SUM(Sales) FROM store_days WHERE Store = ? GROUP BY 1 ORDER BY 1"
        return conn.execute(sql, (int(store),)).fetchall()
    finally:
        conn.close()
