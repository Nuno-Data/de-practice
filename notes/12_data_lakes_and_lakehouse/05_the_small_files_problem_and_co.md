# The Small Files Problem and Compaction

## Summary

Too many small files create **metadata, listing, opening and scheduling overhead**. Compaction rewrites them into fewer useful files.

## Key Concepts

| Cause | Response |
|---|---|
| Frequent micro-batches | Larger batches or compaction |
| Too many partitions | Change layout |
| High write parallelism | Coordinate output files |
| Deletes and updates | Rewrite data and delete files |

- Compaction uses compute and temporarily adds storage
- Coordinate with concurrent writers
- Choose target size from engine and workload

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Iceberg maintenance | S3 Tables, Glue optimizers | Features depend on table type and Lakehouse support |
| Custom compaction | EMR, Glue, Athena where supported | Managed Service for Apache Spark |
| Monitor | Table metadata, CloudWatch | Table metadata, Cloud Monitoring |

## Examples

**Python: compact Delta files**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(5):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    table = DeltaTable(folder)
    print(before, len(table.file_uris()), table.to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 5 1 5. The same rows use fewer active files.

**Python: combine Parquet files**

```python
import tempfile
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    source = root / "source"
    source.mkdir()
    for number in range(4):
        pq.write_table(pa.table({"id": [number]}), source / f"{number}.parquet")
    combined = ds.dataset(source, format="parquet").to_table()
    pq.write_table(combined, root / "compacted.parquet")
    print(len(list(source.iterdir())), pq.read_metadata(root / "compacted.parquet").num_rows)
```

**Output:** 4 4. Plain files also need safe publication.

**Python: estimate target files**

```python
import math

data_gb, target_mb = 20, 512
print(math.ceil(data_gb * 1024 / target_mb))
```

**Output:** 40

**SQL: find partitions to compact**

```sql
CREATE TABLE files AS SELECT * FROM (VALUES ('d1', 2), ('d1', 3), ('d1', 4), ('d2', 300)) AS t(day, size_mb);
SELECT day, COUNT(*) AS files, AVG(size_mb) AS average_mb FROM files GROUP BY day HAVING COUNT(*) >= 3 AND AVG(size_mb) < 64;
```

**Result:** d1 has 3 files averaging 3 MB.

## Common Pitfalls

- Compacting every file after every write
- Choosing one size for every workload
- Deleting old files still needed by readers or time travel
- Ignoring the write that keeps creating small files

## Interview Questions

**1. Why are small files expensive?**

They add metadata, open operations and tasks.

**2. Does compaction change data?**

It should preserve logical rows while changing physical files.

**3. When can old files be removed?**

After retention, readers and recovery needs allow it.

## Links

- Partitioning, Repartition and Coalesce
- Storage Layout Optimization
