"""Day 21. Given: do not edit. Run one .sql file on the analytical database and print the rows.

  python -m scripts.run_sql sql/day21/a5_type_sales.sql
  python -m scripts.run_sql sql/focus_stores.sql --param week_end=2015-07-31
This morning it uses a plain connection. Talk 3 shows why that is not enough for model-written SQL.
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from t2s.model import DB_PATH


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--param", action="append", default=[], help="name=value, for :name in the SQL")
    args = p.parse_args()
    params = dict(x.split("=", 1) for x in args.param)
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.execute(Path(args.file).read_text(encoding="utf-8"), params)
        print(" | ".join(d[0] for d in cur.description))
        for row in cur.fetchall():
            print(" | ".join("" if v is None else str(v) for v in row))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
