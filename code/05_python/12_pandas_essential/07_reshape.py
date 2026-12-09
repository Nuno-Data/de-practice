# pandas Essentials: Reshape

import pandas as pd

wide = pd.DataFrame({"city": ["Porto"], "jan": [10], "feb": [20]})
long = wide.melt(id_vars="city", var_name="month", value_name="total")
print(long.to_dict("records"))

# Output: one row for jan and one for feb
