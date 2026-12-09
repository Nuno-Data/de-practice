# pandas Essentials: Read with explicit types

import io
import pandas as pd

data = io.StringIO("id,date,total\n001,2026-01-01,20.5\n002,2026-01-02,30\n")
df = pd.read_csv(data, dtype={"id": "string"}, parse_dates=["date"])
print(df["id"].tolist(), df["total"].sum())

# Output: ['001', '002'] 50.5
