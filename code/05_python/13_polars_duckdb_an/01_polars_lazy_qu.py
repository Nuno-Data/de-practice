# Polars, DuckDB and PyArrow: Polars lazy query

import polars as pl

df = pl.DataFrame({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
result = (
    df.lazy()
    .filter(pl.col("total") >= 20)
    .group_by("city")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("city")
    .collect()
)
print(result.to_dicts())

# Output: Lisbon 20, Porto 80
