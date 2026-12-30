"""Challenge C, end to end: does XGBoost beat the baseline?

Run:  python -m scripts.run_model
"""
import json

from src.data import RESULTS
from src.evaluate import baseline_store_weekday, mae, mape, rmspe
from src.model import predict_sales, train_xgb
from src.pipeline import GUIDED_FEATURES, train_valid


def main():
    train, valid = train_valid()
    base = baseline_store_weekday(train, valid)
    model = train_xgb(train, GUIDED_FEATURES)
    pred = predict_sales(model, valid, GUIDED_FEATURES)
    rows = {"baseline (store-weekday)": base, "xgboost (guided)": pred}
    print(f"Validation: {len(valid):,} open store-days, 20 Jun to 31 Jul 2015")
    print(f"{'Model':26s}{'MAE':>8s}{'MAPE%':>8s}{'RMSPE%':>8s}")
    out = {}
    for name, p in rows.items():
        out[name] = {"mae": round(mae(valid.Sales, p), 0), "mape": round(mape(valid.Sales, p), 2),
                     "rmspe": round(rmspe(valid.Sales, p), 2)}
        print(f"{name:26s}{out[name]['mae']:8.0f}{out[name]['mape']:8.2f}{out[name]['rmspe']:8.2f}")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "guided_metrics.json").write_text(json.dumps(out, indent=2))
    print("Saved results/guided_metrics.json")


if __name__ == "__main__":
    main()
