# Performance and Memory Profiling: Vectorize a pandas calculation

import pandas as pd

df = pd.DataFrame({"price": [10, 20], "quantity": [2, 3]})
df["total"] = df["price"] * df["quantity"]
print(df["total"].tolist())

# Output: [20, 60]
