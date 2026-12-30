"""Challenge C: XGBoost, predictions and the forecast table."""
import numpy as np
import pandas as pd
import pytest

from src.evaluate import baseline_store_weekday, rmspe
from src.model import forecast_table, predict_sales, train_xgb
from src.pipeline import GUIDED_FEATURES, train_valid


@pytest.fixture(scope="module")
def fitted():
    train, valid = train_valid()
    return train, valid, train_xgb(train, GUIDED_FEATURES)


def test_c1_train_xgb_uses_log_sales(fitted):
    train, _, model = fitted
    raw = model.predict(train[GUIDED_FEATURES].head(50))
    assert raw.max() < 15  # log values, not euros
    assert model.get_params()["n_estimators"] == 300


def test_c2_predict_sales_in_euros(fitted):
    _, valid, model = fitted
    pred = predict_sales(model, valid, GUIDED_FEATURES)
    assert isinstance(pred, np.ndarray) and len(pred) == len(valid)
    assert 1000 < pred.mean() < 20000


def test_c2_beats_the_baseline(fitted):
    train, valid, model = fitted
    model_score = rmspe(valid.Sales, predict_sales(model, valid, GUIDED_FEATURES))
    base_score = rmspe(valid.Sales, baseline_store_weekday(train, valid))
    assert model_score == pytest.approx(13.96, abs=0.3)
    assert model_score < base_score


def test_c3_forecast_table(fitted):
    train, valid, model = fitted
    rows = valid.head(4).copy()
    rows["Open"] = [1, 0, 1, 1]
    out = forecast_table(model, rows, GUIDED_FEATURES)
    assert list(out.columns) == ["Store", "Date", "DayOfWeek", "Open", "Promo", "Forecast"]
    assert out.Forecast[1] == 0
    assert (out.Forecast[[0, 2, 3]] > 0).all()
    assert (out.Forecast == out.Forecast.round(0)).all()
