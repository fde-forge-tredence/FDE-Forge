"""Day 10: what each API endpoint does, as plain functions.

No FastAPI here, so the tests can check every value. app/api.py calls these.
Stages today: R1 Route -> R2 Key -> R3 Limit -> R4 Check input -> R5 Work -> R6 Reply
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from app.answer import ask, load_test_set  # noqa: F401
from app.api_schemas import AskOut  # noqa: F401
from app.chat_logic import OFFLINE_NOTE, TEMPLATE  # noqa: F401
from app.retrieve import top_chunks  # noqa: F401
from app.schemas import REFUSAL  # noqa: F401
from src.dashboard_data import change_vs_last_year, filter_sales, kpi_tiles  # noqa: F401

FIRST_DAY, LAST_DAY = date(2013, 1, 1), date(2015, 7, 31)


def health(df: pd.DataFrame) -> dict:
    """Given. R5 Work for GET /health: is the data loaded?"""
    return {"status": "ok", "stores": int(df["Store"].nunique()), "rows": int(len(df))}


# ---------- Challenge A ----------

def store_kpis(df: pd.DataFrame, store_id: int, start: date, end: date) -> dict | None:
    """A1. R5 Work for GET /store/{store_id}/kpis.

    - If store_id is not in df["Store"], return None (the endpoint turns that into 404).
    - rows = filter_sales(df, store_id, start, end)   (Day 9 B1)
    - If rows is empty, return the dict below with all four numbers 0 and change_vs_last_year None.
    - tiles = kpi_tiles(rows)                          (Day 9 A1)
    - change = change_vs_last_year(all rows of this store in df, end as text "YYYY-MM")  (Day 9 A2)
    Return a dict with exactly these keys, in this order:
      "store", "start", "end"  (start and end as text "YYYY-MM-DD"),
      "sales_per_day", "customers_per_day", "sales_per_customer", "store_days",
      "change_vs_last_year"
    """
    raise NotImplementedError("A1: replace this line with your code")


# ---------- Challenge B ----------

def ask_api(question: str, provider_name: str = "replay") -> AskOut:
    """B2. R5 Work for POST /ask. The question is already checked by AskIn.

    1. If the question is one of the 33 saved questions (same text), use that item.
       Otherwise, if provider_name is "replay", return answer=OFFLINE_NOTE, refused=True, sources=[].
       Otherwise build {"id": "live", "question": question, "chunks": top_chunks(question)}.
    2. Call ask(TEMPLATE, item, provider_name). It returns (prompt, raw, parsed).
    3. parsed is None (contract broken): answer "Sorry, I could not read the answer. Please ask again.",
       refused=True, sources=[].
       parsed.refused: answer=REFUSAL, refused=True, sources=[].
       Otherwise: answer=parsed.answer, refused=False, sources=parsed.citations.
    Return an AskOut.
    """
    raise NotImplementedError("B2: replace this line with your code")
