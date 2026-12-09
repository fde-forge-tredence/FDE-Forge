"""Day 10: the Rossmann store API (FastAPI).

Run from the repo folder:   python -m uvicorn app.api:app --reload
Then open http://127.0.0.1:8000/docs for the Swagger page.
Each endpoint only checks the request and calls a plain function in app/api_logic.py.
"""
from __future__ import annotations

from datetime import date  # noqa: F401

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Path, Query  # noqa: F401

from app.api_logic import FIRST_DAY, LAST_DAY, ask_api, health, store_kpis  # noqa: F401
from app.api_schemas import AskIn, AskOut, HealthOut, StoreKpisOut  # noqa: F401
from app.api_security import rate_limit, require_api_key  # noqa: F401
from app.chat_logic import provider
from src.dashboard_data import load_kept

app = FastAPI(
    title="Rossmann Store API",
    version="1.0.0",
    description="Store numbers and grounded answers for Rossmann store managers. "
                "Every endpoint except /health needs a key in the X-API-Key header.",
)


# ---- Dependencies ----
def get_sales() -> pd.DataFrame:
    """B3 (Challenge B): load the sales rows once for the whole server, not once per call."""
    return load_kept()


def get_provider() -> str:
    """Given. Which model /ask uses: CHAT_PROVIDER, else replay (no key needed)."""
    return provider()


# ---- A2 (Challenge A): GET /health ----


# ---- A3 (Challenge A): GET /store/{store_id}/kpis ----


# ---- B3 (Challenge B): POST /ask ----


# ---- K2 (Challenge 1), V2 (Challenge 2), R2 (Challenge 3) change the endpoints above ----
