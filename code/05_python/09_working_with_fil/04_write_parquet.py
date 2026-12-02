# Working with Files: CSV, JSON, Parquet: Write Parquet with an explicit schema

import pyarrow as pa
import pyarrow.parquet as pq
import tempfile
from pathlib import Path

schema = pa.schema([("id", pa.string()), ("total", pa.float64())])
table = pa.Table.from_pylist([{"id": "001", "total": 20.0}], schema=schema)
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(table, path, compression="zstd")
    print(pq.read_table(path, columns=["id"]).to_pylist())

# Output: [{'id': '001'}]
