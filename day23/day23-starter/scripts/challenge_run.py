"""Challenge, end to end: baseline vs guided vs your model, drivers and the promo what-if.

Run:  python -m scripts.challenge_run
Writes results/metrics.json (your model card uses these numbers).
"""
import json

from src.business import CHALLENGE_FEATURES
from src.drivers import importance_table, promo_what_if
from src.evaluate import baseline_store_weekday, mae, mape, rmspe
from src.model import predict_sales, train_xgb
from src.pipeline import GUIDED_FEATURES, train_valid


def main():
    train, valid = train_valid(with_business=True)
    guided = train_xgb(train, GUIDED_FEATURES)
    mine = train_xgb(train, CHALLENGE_FEATURES)
    preds = {"baseline": baseline_store_weekday(train, valid),
             "guided": predict_sales(guided, valid, GUIDED_FEATURES),
             "challenge": predict_sales(mine, valid, CHALLENGE_FEATURES)}
    out = {"validation": "2015-06-20 to 2015-07-31", "rows": len(valid), "models": {}}
    print(f"Validation: {len(valid):,} open store-days, 20 Jun to 31 Jul 2015")
    print(f"{'Model':12s}{'MAE':>8s}{'MAPE%':>8s}{'RMSPE%':>8s}")
    for name, p in preds.items():
        m = {"mae": round(mae(valid.Sales, p), 0), "mape": round(mape(valid.Sales, p), 2),
             "rmspe": round(rmspe(valid.Sales, p), 2)}
        out["models"][name] = m
        print(f"{name:12s}{m['mae']:8.0f}{m['mape']:8.2f}{m['rmspe']:8.2f}")
    top = importance_table(mine, CHALLENGE_FEATURES).head(5)
    out["features"] = CHALLENGE_FEATURES
    out["top_drivers"] = top.to_dict("records")
    print("Top 5 drivers (your model):")
    for r in top.itertuples():
        print(f"  {r.feature:22s}{r.importance:.3f}")
    if "Promo" in CHALLENGE_FEATURES:
        wi = promo_what_if(mine, valid, CHALLENGE_FEATURES)
        out["promo_what_if"] = wi
        print(f"Promo what-if on the validation days: off {wi['promo_off']:,.0f}  "
              f"on {wi['promo_on']:,.0f}  lift {wi['lift_pct']:+.1f}%")
    from src.data import RESULTS
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "metrics.json").write_text(json.dumps(out, indent=2))
    print("Saved results/metrics.json")


if __name__ == "__main__":
    main()
