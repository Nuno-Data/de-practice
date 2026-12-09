# Working with Files: CSV, JSON, Parquet: The Namibia bug

import io
import pandas as pd

text = "country,total\nNA,5\nPT,7\n"
print(pd.read_csv(io.StringIO(text))["country"].isna().sum())
print(pd.read_csv(io.StringIO(text), keep_default_na=False)["country"].tolist())
print("\ufeffid".encode("utf-8").decode("utf-8-sig"))

# Output: 1 missing value, then ['NA', 'PT'], then id without the invisible mark
