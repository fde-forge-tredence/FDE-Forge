"""Challenge C: train XGBoost and make the 7-day forecast."""
import numpy as np
from xgboost import XGBRegressor


def train_xgb(train, features, seed=23):
    """Train an XGBoost model on the log of sales.

    Model: XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.1,
                        random_state=seed)
    X = train[features]. y = np.log1p(train["Sales"]).
    Fit the model and return it.
    """
    # C1: your code goes here
    raise NotImplementedError("C1")


def predict_sales(model, rows, features):
    """Predict sales in euros.

    The model predicts log sales. Turn them back with np.expm1.
    Return a numpy array, one value per row.
    """
    # C2: your code goes here
    raise NotImplementedError("C2")


def forecast_table(model, rows, features):
    """Make the forecast table for next week.

    rows already hold every feature. Add a column Forecast:
    the predicted sales rounded to whole euros, and 0 when Open is 0.
    Return only the columns Store, Date, DayOfWeek, Open, Promo, Forecast.
    """
    # C3: your code goes here
    raise NotImplementedError("C3")
