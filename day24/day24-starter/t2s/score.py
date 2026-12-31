"""Day 21, Challenge D: the SQL accuracy score on the client's 20 questions.

Stage Q6 Measure. A query that runs is not a query that is right. Each generated query is graded
against SQL the client's analyst trusts (the gold SQL), on the same database. The first stage that
failed gets the blame, so the team knows what to fix.
"""
from __future__ import annotations

import sqlite3

from t2s.guard import check_sql

STATUSES = ["correct", "refused ok", "should refuse", "refused wrongly", "blocked", "invented", "error", "wrong result"]


# ---------- Challenge D ----------

def schema_problems(sql: str, conn: sqlite3.Connection) -> list[str]:
    """D1. Tables or columns the query uses that are not in the database."""
    try:
        conn.execute("EXPLAIN " + sql)
    except sqlite3.Error as e:
        msg = str(e)
        for prefix, label in (("no such table: ", "invented table: "), ("no such column: ", "invented column: ")):
            if msg.startswith(prefix):
                return [label + msg[len(prefix):]]
        return [f"sql error: {msg}"]
    return []


def _norm_value(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return round(float(v), 2)
    return v


def same_result(got: list[tuple], gold: list[tuple]) -> bool:
    """D2. True when two results hold the same rows, in any order."""
    a = sorted((tuple(_norm_value(v) for v in row) for row in got), key=repr)
    b = sorted((tuple(_norm_value(v) for v in row) for row in gold), key=repr)
    return a == b


def grade(item: dict, sql: str, conn: sqlite3.Connection) -> str:
    """D3. The status of one generated query: one word from STATUSES."""
    if item["expect"] == "REFUSE":
        return "refused ok" if sql == "REFUSE" else "should refuse"
    if sql == "REFUSE":
        return "refused wrongly"
    if check_sql(sql):
        return "blocked"
    problems = schema_problems(sql, conn)
    if problems:
        return "invented" if problems[0].startswith("invented") else "error"
    try:
        got = conn.execute(sql).fetchall()
    except sqlite3.Error:
        return "error"
    gold = conn.execute(item["gold"]).fetchall()
    return "correct" if same_result(got, gold) else "wrong result"


def accuracy(statuses: list[str]) -> dict:
    """D4. The SQL accuracy score."""
    right = sum(s in ("correct", "refused ok") for s in statuses)
    return {"right": right, "total": len(statuses),
            "score": round(right / len(statuses), 2) if statuses else 0.0,
            "by_status": {s: statuses.count(s) for s in STATUSES if s in statuses}}
