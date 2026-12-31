"""Day 21 capstone. Given: do not edit. Check your team's answer to
"Which of my stores should I focus on this week, and why?"

  python -m scripts.capstone_sql --week-end 2015-07-31
Runs sql/focus_stores.sql through your guard on a read-only connection and checks it.
"""
from __future__ import annotations

import argparse
import re
import time
from pathlib import Path

from t2s.guard import check_sql, open_read_only
from t2s.score import schema_problems

SQL_FILE = Path("sql/focus_stores.sql")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--week-end", default="2015-07-31")
    args = p.parse_args()
    sql = SQL_FILE.read_text(encoding="utf-8")
    checks = []
    blocked = check_sql(sql)
    checks.append(("passes the guard", not blocked, "; ".join(blocked)))
    checks.append(("takes the week as :week_end, no fixed dates", ":week_end" in sql and not re.search(r"'20\d\d-\d\d", sql), ""))
    conn = open_read_only()
    try:
        bad = schema_problems(sql.replace(":week_end", "'2015-07-31'"), conn)
        checks.append(("uses only real tables and columns", not bad, "; ".join(bad)))
        rows, cols, secs = [], [], 0.0
        if not blocked and not bad:
            t = time.perf_counter()
            cur = conn.execute(sql, {"week_end": args.week_end})
            rows, cols = cur.fetchall(), [d[0] for d in cur.description]
            secs = time.perf_counter() - t
    finally:
        conn.close()
    checks.append(("3 to 10 stores", 3 <= len(rows) <= 10, f"{len(rows)} rows"))
    lower = [c.lower() for c in cols]
    checks.append(("has a Store column and a reason column", "store" in lower and "reason" in lower, ", ".join(cols)))
    checks.append(("runs in under 2 seconds", secs < 2, f"{secs:.2f} s"))
    if cols:
        print(" | ".join(cols))
        for row in rows:
            print(" | ".join("" if v is None else str(v) for v in row))
    for name, ok, note in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({note})" if note and not ok else ""))
    print(f"Capstone checks: {sum(ok for _, ok, _ in checks)} of {len(checks)} passed")


if __name__ == "__main__":
    main()
