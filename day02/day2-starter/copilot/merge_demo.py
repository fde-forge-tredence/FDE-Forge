import io

import pandas as pd

train = pd.DataFrame({"Store": [1, 2, 3], "Sales": [5000, 6000, 7000]})
store_csv = "Store,StoreType\n001,a\n002,c\n003,a\n"  # how the client's export arrives
store = pd.read_csv(io.StringIO(store_csv), dtype=str)

merged = train.merge(store, on="Store", how="left")
print(len(merged), "rows,", merged["StoreType"].isna().sum(), "missing StoreType")
