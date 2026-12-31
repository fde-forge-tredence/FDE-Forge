"""Day 21. Given: do not edit. Build the analytical database and check it (Challenge A).

  python -m scripts.build_sql_db
Writes data/analytics/rossmann.db (built on your laptop, not committed). Run it again at any time:
it starts from the two CSV files each time.
"""
from __future__ import annotations

import sqlite3

from t2s.model import DB_PATH, build_db, check_model, make_store_days, make_stores, read_raw


def main() -> None:
    train, store = read_raw()
    stores = make_stores(store)
    days = make_store_days(train, stores)
    counts = build_db(DB_PATH, stores, days)
    print(f"Q1 Model: {DB_PATH}")
    for name, n in counts.items():
        print(f"  {name:<11}{n:>7} rows")
    conn = sqlite3.connect(DB_PATH)
    try:
        problems = check_model(conn)
    finally:
        conn.close()
    print("Check: " + ("clean" if not problems else "; ".join(problems)))


if __name__ == "__main__":
    main()
