# Polars, DuckDB and PyArrow: DuckDB over Parquet

import duckdb, tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(pa.table({"id": [1, 2], "total": [20, 80]}), path)
    with duckdb.connect() as db:
        print(db.execute("SELECT id FROM read_parquet(?) WHERE total > 50", [str(path)]).fetchall())

# Output: [(2,)]
