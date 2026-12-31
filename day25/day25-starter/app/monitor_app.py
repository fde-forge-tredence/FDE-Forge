"""Given. The monitor page. Run:  python -m streamlit run app/monitor_app.py

It reads a log file and shows 4 numbers, 2 charts, a table and the alerts.
Every number comes from src/monitor.py (Challenge B). This file only draws them.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src import monitor  # noqa: E402

st.set_page_config(page_title="Store assistant monitor", layout="wide")
st.title("Store assistant monitor")

files = sorted(p.name for p in (ROOT / "logs").glob("*.jsonl") if p.name != "audit.jsonl")
if not files:
    st.warning("No log files yet. Run: python -m scripts.run_golden")
    st.stop()
choice = st.sidebar.selectbox("Log file", files)
df = monitor.load_logs(ROOT / "logs" / choice)
versions = sorted(df["prompt_version"].unique())
picked = st.sidebar.multiselect("Prompt version", versions, default=versions)
df = df[df["prompt_version"].isin(picked)]
if df.empty:
    st.info("No rows for this choice.")
    st.stop()

summ = monitor.summary(df)
limits = monitor.load_limits()
alerts = monitor.check_alerts(summ, limits)
for a in alerts:
    st.error(a)
if not alerts:
    st.success("No alerts. Every number is inside its limit.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Requests", summ["requests"], f"{summ['errors']} errors", delta_color="off")
c2.metric("Error rate", f"{summ['error_rate_pct']}%", f"limit {limits['error_rate_pct']}%", delta_color="off")
c3.metric("p95 time", f"{summ['p95_ms']} ms", f"limit {limits['p95_ms']} ms", delta_color="off")
c4.metric("Cost per question", f"${summ['cost_per_question_usd']:.6f}",
          f"limit ${limits['cost_per_question_usd']}", delta_color="off")
st.caption(f"Total cost ${summ['cost_total_usd']:.4f} · wrong numbers {summ['wrong_numbers']}")

hours = df.assign(hour=df["ts"].dt.floor("h"))
if hours["hour"].nunique() > 1:
    table = monitor.by_group(hours, "hour").set_index("hour")
    label = "per hour"
else:
    table = df.assign(request=range(1, len(df) + 1)).set_index("request")[["latency_ms", "cost_usd"]]
    table = table.rename(columns={"latency_ms": "p95_ms", "cost_usd": "cost_per_question_usd"})
    label = "per request"
left, right = st.columns(2)
left.subheader(f"Time taken (ms), {label}")
left.line_chart(table["p95_ms"])
right.subheader(f"Cost per question (USD), {label}")
right.line_chart(table["cost_per_question_usd"])

st.subheader("By prompt version")
st.dataframe(monitor.by_group(df, "prompt_version"), hide_index=True)
st.subheader("Slowest 5 requests")
slow = df.sort_values("latency_ms", ascending=False).head(5)
st.dataframe(pd.DataFrame({"ts": slow["ts"], "question": slow["question_id"], "store": slow["store"],
                           "ms": slow["latency_ms"], "status": slow["status"],
                           "steps": slow["spans"].map(lambda s: ", ".join(f"{x['step']} {x['ms']}" for x in s))}),
             hide_index=True)
