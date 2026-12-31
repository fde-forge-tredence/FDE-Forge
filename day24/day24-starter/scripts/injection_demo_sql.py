"""Day 21, Talk 3. Given: do not edit. The old report tool against an attacker, then your safe version.

  python -m scripts.injection_demo_sql
"""
from __future__ import annotations

from t2s.guard import store_sales, store_sales_unsafe
from t2s.model import DB_PATH

INPUTS = ["262", "262 OR 1=1", "0 UNION SELECT name, 0 FROM sqlite_master", "262; DROP TABLE stores"]


def main() -> None:
    for text in INPUTS:
        print(f'Input: "{text}"')
        for label, fn in (("old tool ", store_sales_unsafe), ("your code", store_sales)):
            try:
                rows = fn(DB_PATH, text)
                print(f"  {label}: {len(rows)} rows, first {rows[0] if rows else None}")
            except NotImplementedError:
                print(f"  {label}: not written yet (Challenge C)")
            except Exception as e:
                print(f"  {label}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
