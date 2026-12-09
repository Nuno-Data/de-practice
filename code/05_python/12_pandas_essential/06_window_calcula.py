# pandas Essentials: Window calculations

import pandas as pd

df = pd.DataFrame({"city": ["P", "P", "L"], "day": [1, 2, 1], "total": [10, 20, 5]})
df = df.sort_values(["city", "day"])
df["running"] = df.groupby("city")["total"].cumsum()
df["previous"] = df.groupby("city")["total"].shift()
print(df["running"].tolist())

# Output: [5, 10, 30]
