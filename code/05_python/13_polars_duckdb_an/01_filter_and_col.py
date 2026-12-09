# Polars, DuckDB and PyArrow: Filter and columns pushed to Parquet

import duckdb, tempfile
import polars as pl
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "t.parquet").as_posix()
    pl.DataFrame({"id": range(100_000), "city": ["Porto", "Faro"] * 50_000, "x": range(100_000)}).write_parquet(path)
    lazy = pl.scan_parquet(path).filter(pl.col("id") < 10).select("city")
    plan = lazy.explain()
    print(lazy.collect().height, "PROJECT" in plan, "SELECTION" in plan)
    print(duckdb.sql(f"SELECT COUNT(*) FROM read_parquet('{path}') WHERE id < 10").fetchall()[0][0])

# Output: 10 True True, then 10. The plan shows the projection and the selection at the scan.
