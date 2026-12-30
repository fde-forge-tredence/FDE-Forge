import pandas as pd


def frame(rows, cols=("Store", "Date", "Sales")):
    df = pd.DataFrame(rows, columns=list(cols))
    df["Date"] = pd.to_datetime(df["Date"])
    return df
