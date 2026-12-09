# Polars, DuckDB and PyArrow: Convert between Arrow, pandas and Polars

import polars as pl
import pyarrow as pa

table = pa.table({"id": [1, 2], "city": ["Porto", "Lisbon"]})
print(table.to_pandas().shape, pl.from_arrow(table).shape)

# Output: (2, 2) (2, 2)
