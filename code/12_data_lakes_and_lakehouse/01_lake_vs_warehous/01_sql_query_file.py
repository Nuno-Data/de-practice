# Lake vs Warehouse vs Lakehouse: SQL: query files without loading a table

import duckdb, tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(pa.table({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]}), path)
    with duckdb.connect() as db:
        print(db.execute("SELECT city, SUM(total) FROM read_parquet(?) GROUP BY city ORDER BY city", [str(path)]).fetchall())

# Output: [('Lisbon', 20), ('Porto', 80)]
