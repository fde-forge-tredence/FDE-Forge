import pandas as pd
THRESH = 0.1
def report(f):
    global df
    try:
        df = pd.read_csv(f)
    except:
        print("error")
        return -1
    df = df[df.Open == 1]
    out = df.groupby("Store").Sales.mean()
    print(out[out < out.mean() * (1 - THRESH)])
    return out
