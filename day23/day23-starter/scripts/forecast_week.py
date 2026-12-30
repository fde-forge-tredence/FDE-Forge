"""Capstone: forecast 1 to 7 Aug 2015 for every store, for the assistant and the dashboard.

Run:  python -m scripts.forecast_week               (guided model)
      python -m scripts.forecast_week challenge     (your challenge model)
Writes results/forecast_next_week.csv, .json and forecast_dashboard.html.
"""
import json
import sys

import pandas as pd

from src.data import RESULTS, load_next_week, load_sales, load_stores, open_days
from src.model import forecast_table, train_xgb
from src.pipeline import GUIDED_FEATURES, build_features


def main(which="guided"):
    history = open_days(load_sales())
    stores = load_stores() if which == "challenge" else None
    if which == "challenge":
        from src.business import CHALLENGE_FEATURES as features
    else:
        features = GUIDED_FEATURES
    train = build_features(history, history, stores)
    model = train_xgb(train, features)
    rows = build_features(load_next_week(), history, stores)
    table = forecast_table(model, rows, features)

    # Last 4 weeks (4 to 31 Jul 2015), average sales per week, per store.
    recent = history[history.Date >= "2015-07-04"].groupby("Store").Sales.sum() / 4
    week = table.groupby("Store").Forecast.sum().rename("forecast_week").to_frame()
    week["avg_last_4_weeks"] = recent.round(0)
    week["change_pct"] = ((week.forecast_week - week.avg_last_4_weeks) / week.avg_last_4_weeks * 100).round(1)
    week["promo_days_next_week"] = table.groupby("Store").Promo.sum()
    week["promo_days_last_4_weeks"] = history[history.Date >= "2015-07-04"].groupby("Store").Promo.sum()

    RESULTS.mkdir(exist_ok=True)
    table.assign(Date=table.Date.dt.strftime("%Y-%m-%d")).to_csv(RESULTS / "forecast_next_week.csv", index=False)
    payload = {"model": which, "features": features, "week": "2015-08-01 to 2015-08-07",
               "stores": [{"store": int(s), **{k: float(v) for k, v in r.items()}} for s, r in week.iterrows()],
               "daily": [{"store": int(r.Store), "date": f"{r.Date:%Y-%m-%d}", "forecast": float(r.Forecast)}
                         for r in table.itertuples()]}
    (RESULTS / "forecast_next_week.json").write_text(json.dumps(payload, indent=1))
    write_dashboard(week, which)

    print(f"Model: {which}  Week: 1 to 7 Aug 2015  Stores: {len(week)}")
    print(f"Chain total forecast: {week.forecast_week.sum():,.0f} euros")
    print("Store 1, day by day:")
    for r in table[table.Store == 1].itertuples():
        print(f"  {r.Date:%a %d %b}  open={r.Open}  promo={r.Promo}  forecast={r.Forecast:,.0f}")
    print("Saved results/forecast_next_week.csv, .json and forecast_dashboard.html")


def write_dashboard(week, which):
    """A plain HTML table the dashboard (or a browser) can show. No extra installs."""
    rows = "".join(
        f"<tr><td>{s}</td><td>{r.forecast_week:,.0f}</td><td>{r.avg_last_4_weeks:,.0f}</td>"
        f"<td style='color:{'#b00' if r.change_pct < 0 else '#070'}'>{r.change_pct:+.1f}%</td></tr>"
        for s, r in week.sort_values("change_pct").iterrows())
    html = (f"<!doctype html><meta charset='utf-8'><title>Forecast 1-7 Aug 2015</title>"
            f"<h1>Store forecast, 1 to 7 Aug 2015 ({which} model)</h1>"
            "<table border=1 cellpadding=4><tr><th>Store</th><th>Forecast week</th>"
            f"<th>Avg week, last 4</th><th>Change</th></tr>{rows}</table>")
    (RESULTS / "forecast_dashboard.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "guided")
