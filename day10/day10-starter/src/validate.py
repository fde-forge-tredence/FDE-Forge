"""Reference answer for Lab A. One way that passes all 9 tests."""
import pandas as pd

MIN_STORE, MAX_STORE = 1, 1115


def validate_sales(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split rows into (valid_df, rejects_df). Never drop a row silently.

    rejects_df has every original column plus a "reason" column.
    len(valid_df) + len(rejects_df) == len(df).
    """
    reasons = pd.Series("", index=df.index)

    def flag(mask: pd.Series, text: str) -> None:
        reasons[mask] = reasons[mask].where(reasons[mask] == "", reasons[mask] + "; ") + text

    dates = pd.to_datetime(df["Date"], format="%Y-%m-%d", errors="coerce")
    flag(dates.isna(), "bad date")
    flag(~df["Store"].between(MIN_STORE, MAX_STORE), "store out of range")
    flag((df["Sales"] < 0) | (df["Customers"] < 0), "negative value")
    flag((df["Open"] == 0) & (df["Sales"] > 0), "closed but has sales")
    flag((df["Open"] == 1) & (df["Customers"] == 0) & (df["Sales"] > 0), "sales without customers")
    flag(df.duplicated(subset=["Store", "Date"], keep="first"), "duplicate store-date")

    bad = reasons != ""
    valid = df[~bad].copy()
    rejects = df[bad].copy()
    rejects["reason"] = reasons[bad]
    return valid, rejects
