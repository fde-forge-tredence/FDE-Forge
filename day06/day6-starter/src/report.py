"""Store reports used by the client dashboard."""
import pandas as pd


def weekly_sales_by_store(df):
    # Guided Lab B: refactor THIS function only (lines 5-28).
    # It works, and the tests pass. It is slow and hard to read.
    out = {}
    for i, r in df.iterrows():
        if r["Open"] == 1:
            d = pd.to_datetime(r["Date"], format="%Y-%m-%d")
            w = d.isocalendar()[1]
            k = (r["Store"], w)
            if k not in out:
                out[k] = [0, 0, 0]
            out[k][0] = out[k][0] + r["Sales"]
            out[k][1] = out[k][1] + r["Customers"]
            out[k][2] = out[k][2] + 1
    rows = []
    for k in out:
        s = out[k]
        rows.append({"Store": k[0], "Week": k[1],
                     "TotalSales": s[0],
                     "AvgCustomers": round(s[1] / s[2], 1)})
    res = pd.DataFrame(rows)
    res = res.sort_values(["Store", "Week"])
    res = res.reset_index(drop=True)
    return res


# UAT-LOCKED: signed off by the client on 20 Nov 2026. Do not change.
def promo_uplift(df: pd.DataFrame) -> pd.DataFrame:
    """Average sales on promo vs non-promo open days, per store."""
    open_days = df[df["Open"] == 1]
    means = open_days.groupby(["Store", "Promo"])["Sales"].mean().unstack()
    means.columns = ["NoPromo", "Promo"]
    means["UpliftPct"] = ((means["Promo"] / means["NoPromo"] - 1) * 100).round(1)
    return means.reset_index()
