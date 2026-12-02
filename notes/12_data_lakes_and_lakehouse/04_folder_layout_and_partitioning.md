# Folder Layout and Partitioning

## Summary

Folder partitioning can let engines skip files, while open table formats may hide physical paths. Choose a layout from **filters, data size and maintenance**.

## Key Concepts

| Choice | Risk |
|---|---|
| Date | Often useful for time filters |
| Customer ID | May create too many partitions |
| Region | May be uneven |
| Deep nesting | Many small directories |

- Hive style uses names such as order_date=2026-01-01
- **Hidden partitioning** derives partitions without requiring users to filter a partition column
- Partition evolution lets a table change its specification

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| File partitions | S3 and Athena | Cloud Storage and BigQuery external tables |
| Managed Iceberg partitions | Glue, Athena, EMR | Lakehouse, BigQuery, Spark |
| Catalog | Glue Data Catalog | Lakehouse runtime catalog |

## Examples

**Python: write and read Hive partitions**

```python
import duckdb, tempfile
import pyarrow as pa
import pyarrow.dataset as ds

with tempfile.TemporaryDirectory() as folder:
    table = pa.table({"id": [1, 2, 3], "day": ["2026-01-01", "2026-01-01", "2026-01-02"]})
    ds.write_dataset(table, folder, format="parquet", partitioning=ds.partitioning(pa.schema([("day", pa.string())]), flavor="hive"))
    with duckdb.connect() as db:
        query = "SELECT COUNT(*) FROM read_parquet(?, hive_partitioning=true) WHERE CAST(day AS VARCHAR) = '2026-01-01'"
        print(db.execute(query, [folder + "/**/*.parquet"]).fetchone()[0])
```

**Output:** 2

**Python: compare partition choices**

```python
daily_gb = 2
for name, partitions in [("day", 1), ("day and city", 20), ("day and customer", 10_000)]:
    print(name, round(daily_gb * 1024 / partitions, 2), "MB")
```

**Output:** 2048.0, 102.4 and 0.2 MB. The last choice creates tiny partitions.

**Python: Iceberg partition pruning**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.transforms import IdentityTransform

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2, 3], "region": ["north", "north", "south"]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    with table.update_spec() as update:
        update.add_field("region", IdentityTransform(), "region")
    table.append(data)
    tasks = list(table.scan(row_filter="region = 'south'").plan_files())
    print(table.scan().to_arrow().num_rows, len(tasks))
```

**Output:** 3 1. The filter plans only the south file. Month and day transforms need the optional pyiceberg-core package.

**Spark SQL: hidden partitioning**

```text
CREATE TABLE lake.orders (id BIGINT, ordered_at TIMESTAMP)
USING iceberg
PARTITIONED BY (day(ordered_at));
```

## Common Pitfalls

- Partitioning by near-unique values
- Exposing physical layout to every user
- Creating deep empty prefixes
- Changing partitions without checking old data and queries

## Interview Questions

**1. What is hidden partitioning?**

The table derives partitions, so queries filter normal columns.

**2. How do you choose a partition?**

Use common filters, balanced data, useful file sizes and lifecycle.

**3. What is partition evolution?**

Changing future partitioning while table metadata preserves older layouts.

## Links

- Partitioning and Sharding
- Partitioning and Clustering
