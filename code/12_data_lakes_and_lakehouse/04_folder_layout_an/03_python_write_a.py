# Folder Layout and Partitioning: Python: write and read Hive partitions

import duckdb, tempfile
import pyarrow as pa
import pyarrow.dataset as ds

with tempfile.TemporaryDirectory() as folder:
    table = pa.table({"id": [1, 2, 3], "day": ["2026-01-01", "2026-01-01", "2026-01-02"]})
    ds.write_dataset(table, folder, format="parquet", partitioning=ds.partitioning(pa.schema([("day", pa.string())]), flavor="hive"))
    with duckdb.connect() as db:
        query = "SELECT COUNT(*) FROM read_parquet(?, hive_partitioning=true) WHERE CAST(day AS VARCHAR) = '2026-01-01'"
        print(db.execute(query, [folder + "/**/*.parquet"]).fetchone()[0])

# Output: 2
