# pandas Essentials: Filter, derive and aggregate

import pandas as pd

df = pd.DataFrame({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
result = (
    df.loc[df["total"] >= 20]
    .assign(with_tax=lambda x: x["total"] * 1.23)
    .groupby("city", as_index=False)
    .agg(orders=("total", "size"), revenue=("total", "sum"))
)
print(result.to_dict("records"))

# Output: Lisbon has 1 order and 20. Porto has 2 orders and 80.
