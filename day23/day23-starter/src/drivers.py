"""Challenge: driver analysis. What moves the forecast?"""
import numpy as np
import pandas as pd

from src.model import predict_sales


def importance_table(model, features):
    """Return a DataFrame with columns feature and importance.

    importance = model.feature_importances_, rounded to 3 places.
    Sort from the most to the least important. Fresh index (0, 1, 2, ...).
    """
    # CH2: your code goes here
    raise NotImplementedError("CH2")


def promo_what_if(model, rows, features):
    """What does the model say a promo is worth on these rows?

    If "Promo" is not in features, raise ValueError.
    Predict every row twice: once with Promo set to 0, once with Promo set to 1.
    Do not change rows. Return a dict:
      promo_off  average predicted sales with Promo 0, rounded to 0 places
      promo_on   average predicted sales with Promo 1, rounded to 0 places
      lift_pct   (promo_on - promo_off) / promo_off * 100, rounded to 1 place
    """
    # CH3: your code goes here
    raise NotImplementedError("CH3")
