"""Given. The dashboard numbers in the terminal (the same numbers as the Streamlit page).

Run:  python -m scripts.monitor_report                       (logs/golden.jsonl)
      python -m scripts.monitor_report logs/incident_night.jsonl
"""
import sys

import pandas as pd

from src import monitor

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "logs/golden.jsonl"
    df = monitor.load_logs(path)
    s = monitor.summary(df)
    print(f"Log: {path}")
    for k, v in s.items():
        print(f"  {k:22s} {monitor.show(v)}")
    print("\nBy prompt version:")
    print(monitor.by_group(df, "prompt_version").to_string(index=False))
    if df["ts"].dt.floor("h").nunique() > 1:
        df["hour"] = df["ts"].dt.floor("h").dt.strftime("%d %b %H:00")
        df["hour_sort"] = df["ts"].dt.floor("h")
        print("\nBy hour:")
        hours = monitor.by_group(df, "hour_sort").rename(columns={"hour_sort": "hour"})
        hours["hour"] = pd.to_datetime(hours["hour"]).dt.strftime("%d %b %H:00")
        print(hours.to_string(index=False))
    alerts = monitor.check_alerts(s, monitor.load_limits())
    print("\n" + ("\n".join(alerts) if alerts else "No alerts."))
