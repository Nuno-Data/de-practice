# pandas Essentials: Keep the latest row

import pandas as pd

df = pd.DataFrame({
    "id": [1, 1, 2], "version": [1, 2, 1], "city": ["Porto", "Lisbon", "Faro"]
})
latest = df.sort_values("version").drop_duplicates("id", keep="last").sort_values("id")
print(latest[["id", "city"]].to_dict("records"))

# Output: 1 Lisbon, 2 Faro
