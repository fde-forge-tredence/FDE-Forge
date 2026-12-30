"""Challenge A, end to end: score two baselines on the 6 validation weeks.

Run:  python -m scripts.run_baseline
"""
from src.data import CUTOFF, load_sales, open_days
from src.evaluate import baseline_last_week, baseline_store_weekday, mae, mape, rmspe, time_split


def main():
    history = open_days(load_sales())
    train, valid = time_split(history, CUTOFF)
    print(f"Train: {len(train):,} open store-days, {train.Date.min():%d %b %Y} to {train.Date.max():%d %b %Y}")
    print(f"Valid: {len(valid):,} open store-days, {valid.Date.min():%d %b %Y} to {valid.Date.max():%d %b %Y}")
    print(f"{'Baseline':26s}{'Rows':>6s}{'MAE':>8s}{'MAPE%':>8s}{'RMSPE%':>8s}")
    for name, pred in [("Same day last week", baseline_last_week(history, valid)),
                       ("Store-weekday average", baseline_store_weekday(train, valid))]:
        has = pred.notna()
        a, p = valid.loc[has, "Sales"], pred[has]
        print(f"{name:26s}{has.sum():6d}{mae(a, p):8.0f}{mape(a, p):8.2f}{rmspe(a, p):8.2f}")


if __name__ == "__main__":
    main()
