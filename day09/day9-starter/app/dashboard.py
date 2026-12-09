"""Day 9: the Store Performance Dashboard (Streamlit).

Run from the repo folder:   python -m streamlit run app/dashboard.py
Streamlit runs this whole file again from the top after every click.
Each "P" block below is one step on the Day 9 page. Replace its st.info(...) line with your code.
"""
import sys
from datetime import date
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "src" and "app" import

from app.feedback import feedback_summary, load_feedback  # noqa: E402,F401
from src.charts import bar, line  # noqa: E402,F401
from src.dashboard_data import (  # noqa: E402,F401
    ALL_STORES, add_to_shortlist, change_vs_last_year, compare_stores,
    filter_sales, kpi_tiles, load_kept, store_card,
)
from src.eda import monthly_trend, weekday_pattern  # noqa: E402,F401

FIRST_DAY, LAST_DAY = date(2013, 1, 1), date(2015, 7, 31)

st.set_page_config(page_title="Store Performance", layout="wide")
st.title("Store Performance Dashboard")
st.caption("Rossmann sample: 62 stores, 1 Jan 2013 to 31 Jul 2015. Open days only.")

# ---- P4 (Challenge B): load the data once, not on every click ----
kept = load_kept()

# ---- P5 (Challenge B): the manager picks a store and dates in the sidebar ----
# For now: all stores, 1 Jan 2015 to 31 Jul 2015. P5 replaces the next 2 lines.
store = ALL_STORES
view = kept[kept["Date"] >= "2015-01-01"]

# ---- P1 (Challenge A): four KPI tiles in one row ----
st.info("P1: the four KPI tiles go here")

# ---- P2 (Challenge A): sales trend, one point per month ----
st.info("P2: the monthly trend chart goes here")

# ---- P3 (Challenge A): which weekdays sell most ----
st.info("P3: the weekday chart goes here")

# ---- P6 (Challenge B): drill-down card and a shortlist that survives clicks ----
st.info("P6: the store card and the shortlist go here")

# ---- F4 (Challenge 1): what managers think of the chat answers ----
st.info("F4: the feedback tiles go here")
