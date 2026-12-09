# pandas Essentials: Validate a join

import pandas as pd

orders = pd.DataFrame({"id": [10, 11], "customer_id": [1, 99]})
customers = pd.DataFrame({"customer_id": [1], "name": ["Ana"]})
joined = orders.merge(
    customers, on="customer_id", how="left", validate="many_to_one", indicator=True
)
print(joined.loc[joined["_merge"] == "left_only", "id"].tolist())

# Output: [11]
