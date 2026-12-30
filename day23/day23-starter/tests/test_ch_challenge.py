"""Challenge acceptance tests: business features, drivers, beat the target."""
import pandas as pd
import pytest

from src.business import CHALLENGE_FEATURES, add_business_features
from src.data import load_stores
from src.drivers import importance_table, promo_what_if
from src.evaluate import rmspe
from src.model import predict_sales, train_xgb
from src.pipeline import GUIDED_FEATURES, train_valid

TARGET = 12.5


def rows_for(store, date, holiday="0"):
    d = pd.Timestamp(date)
    return pd.DataFrame({"Store": [store], "Date": [d], "StateHoliday": [holiday],
                         "Year": [d.year], "Month": [d.month],
                         "WeekOfYear": [int(d.isocalendar().week)]})


def test_ch1_store_1():
    out = add_business_features(rows_for(1, "2015-07-31"), load_stores())
    r = out.iloc[0]
    assert r.StateHolidayFlag == 0 and r.StoreTypeCode == 2 and r.AssortmentCode == 0
    assert r.CompetitionDistance == 1270
    assert r.CompetitionOpenMonths == 82   # Sep 2008 to Jul 2015
    assert r.Promo2Active == 0


def test_ch1_missing_competition_and_holiday():
    out = add_business_features(rows_for(26, "2014-12-25", holiday="c"), load_stores())
    r = out.iloc[0]
    assert r.StateHolidayFlag == 1 and r.StoreTypeCode == 3
    assert r.CompetitionOpenMonths == 0


def test_ch1_promo2_starts_on_its_week():
    stores = load_stores()
    s = stores[stores.Promo2 == 1].iloc[0]
    year, week = int(s.Promo2SinceYear), int(s.Promo2SinceWeek)
    start = pd.Timestamp.fromisocalendar(year, week, 3)
    before = add_business_features(rows_for(s.Store, start - pd.Timedelta(days=7)), stores)
    on = add_business_features(rows_for(s.Store, start), stores)
    assert before.Promo2Active[0] == 0 and on.Promo2Active[0] == 1


def test_ch1_competitor_not_open_yet():
    stores = load_stores()
    s = stores.dropna(subset=["CompetitionOpenSinceYear"]).sort_values("CompetitionOpenSinceYear").iloc[-1]
    out = add_business_features(rows_for(s.Store, "2013-01-01"), stores)
    assert out.CompetitionOpenMonths[0] >= 0


@pytest.fixture(scope="module")
def challenge():
    train, valid = train_valid(with_business=True)
    return train, valid, train_xgb(train, CHALLENGE_FEATURES)


def test_ch2_importance_table(challenge):
    _, _, model = challenge
    table = importance_table(model, CHALLENGE_FEATURES)
    assert list(table.columns) == ["feature", "importance"]
    assert sorted(table.feature) == sorted(CHALLENGE_FEATURES)
    assert list(table.importance) == sorted(table.importance, reverse=True)
    assert table.importance.sum() == pytest.approx(1.0, abs=0.01)


def test_ch3_promo_what_if(challenge):
    _, valid, model = challenge
    before = valid.Promo.copy()
    result = promo_what_if(model, valid, CHALLENGE_FEATURES)
    assert set(result) == {"promo_off", "promo_on", "lift_pct"}
    assert result["promo_on"] > result["promo_off"]
    expected = round((result["promo_on"] - result["promo_off"]) / result["promo_off"] * 100, 1)
    assert result["lift_pct"] == pytest.approx(expected, abs=0.1)
    assert valid.Promo.equals(before)


def test_ch3_promo_what_if_needs_promo():
    train, valid = train_valid()
    model = train_xgb(train.head(500), GUIDED_FEATURES)
    with pytest.raises(ValueError):
        promo_what_if(model, valid.head(5), GUIDED_FEATURES)


def test_ch4_beats_the_client_target(challenge):
    train, valid, model = challenge
    score = rmspe(valid.Sales, predict_sales(model, valid, CHALLENGE_FEATURES))
    guided = rmspe(valid.Sales, predict_sales(train_xgb(train, GUIDED_FEATURES), valid, GUIDED_FEATURES))
    assert score <= TARGET, f"RMSPE {score:.2f}% is above the client's target of {TARGET}%"
    assert score < guided
