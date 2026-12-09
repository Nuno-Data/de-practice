# pandas Essentials: Three surprises in one example

import pandas as pd

a, b = pd.Series([1, 2], index=[0, 1]), pd.Series([10, 20], index=[1, 2])
print((a + b).isna().sum())
left = pd.DataFrame({"k": [None, 1.0]})
right = pd.DataFrame({"k": [None, 1.0], "v": ["n", "x"]})
print(left.merge(right, on="k").shape[0])
s = pd.DataFrame({"g": ["x", None], "t": [1, 2]})
print(s.groupby("g")["t"].sum().sum(), s.groupby("g", dropna=False)["t"].sum().sum())

# Output: 2 missing values from alignment, then 2 rows because null keys match, then 1 and 3 because groupby drops null groups
