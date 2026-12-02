# Polars, DuckDB and PyArrow: Polars window

import polars as pl

df = pl.DataFrame({"city": ["P", "P", "L"], "total": [10, 20, 5]})
result = df.with_columns(pl.col("total").sum().over("city").alias("city_total"))
print(result["city_total"].to_list())

# Output: [30, 30, 5]
