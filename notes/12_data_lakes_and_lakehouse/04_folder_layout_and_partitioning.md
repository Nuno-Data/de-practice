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

## Deep Dive

**What a folder does**

With Hive-style paths such as order_date=2026-01-01, the engine reads the value from the path and ignores other folders. The column is usually not inside the file. This works with every engine and has three weaknesses: the user must filter that exact column, changing the layout means rewriting, and a metastore must know every folder.

**The user problem**

A table partitioned by order_date and containing ordered_at. A user filters ordered_at between two timestamps, which is natural. No pruning happens, since the engine does not know that order_date comes from ordered_at. Iceberg hidden partitioning stores the relation (day of ordered_at), so a filter on ordered_at prunes. This is the single best example to explain hidden partitioning.

**Size decides**

Target files of about 128 to 512 MB and partitions with at least one of them, better several. With 20 GB per day, daily partitions hold about 80 files of 256 MB, good. Add 50 countries and 24 hours and each folder has 17 MB. With 500 MB per day, use months. Calculate before choosing.

**Too many partitions**

A million partitions means a million entries in a metastore, long planning, many tiny files and slow repairs. Each writing task may open one file per partition: 200 tasks x 365 days = 73,000 files in one backfill. Repartition by the partition column before writing so that each partition is written by few tasks.

**High-cardinality filters**

For customer_id do not create folders. Use bucketing (a hash into a fixed number), sorting within files so min and max skip, Z-order or clustering for several columns, or a bloom filter for exact lookups. Partition for time and lifecycle, sort for the rest.

**Z-order in plain words**

Sorting by (a, b) makes a perfect and b useless alone. Z-order mixes the bits of both, so nearby values of each stay reasonably together, and both filters skip a part. Neither is perfect. Use it for two to four columns often filtered independently. Delta liquid clustering goes further: clustering keys can be changed without rewriting everything.

**Writing safely**

Overwriting a Hive partition of plain files is delete plus write, and a reader can see nothing in between. Dynamic partition overwrite in Spark replaces only partitions in the output, while static mode removes everything else, a well-known accident. With table formats a replacement is one commit.

**Skewed partitions**

If one country is 70 percent, partitions by country are uneven, and a task processing it runs long. Combine a time partition with sort, or bucket inside the large partition.

**Partition values that bite**

Null becomes a special default folder. Time zones make an event belong to another day: define UTC or business time once. Types inferred from paths can be wrong, so 007 becomes 7. Names with special characters are encoded. Declare the type.

**Changing a layout**

With plain files: write new, validate, switch, keep the old. With Iceberg partition evolution new data uses the new spec and old data keeps the old, and planning handles both. It does not rewrite history by itself, so old periods remain slow until you rewrite.

**How many files will a backfill make?**

```python
tasks, days, daily_gb = 200, 365, 2
without = tasks * days
file_mb = daily_gb * 1024 / tasks
print(without, round(file_mb, 1), days * 8, daily_gb * 1024 / 8)
```

**Output:** 73000 10.2 2920 256.0. Without repartitioning there are 73,000 files of about 10 MB. With 8 files per day there are 2,920 of 256 MB.

**Hidden partitioning (simulation): filter on the timestamp**

```python
from datetime import datetime

files = {}
for id_, day in [(1, 1), (2, 2), (3, 3)]:
    ordered_at = datetime(2026, 1, day, 10)
    files.setdefault(ordered_at.date(), []).append((id_, ordered_at))

def scan(since):
    read = [rows for day, rows in files.items() if day >= since.date()]
    return len(read), [id_ for rows in read for id_, at in rows if at >= since]

print(len(files), scan(datetime(2026, 1, 3)))
```

**Output:** 3 (1, [3]). Three files exist and one is read. The table knows that the partition is the day of ordered_at, so the query filters only the timestamp. This is a model of what Iceberg does.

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

## Interview Answers in Depth

**How do you choose partitions in a lake?**

**Strong answer:** From common filters, lifecycle and data size. Usually time, at the unit giving partitions with several good files. High-cardinality columns are handled by sorting or clustering. I check planning time, scanned files and file sizes after real use.

**Follow-up: what is hidden partitioning?** The format stores how partitions derive from a column, so users filter the natural column and layout can evolve.

**Dynamic or static partition overwrite?**

**Strong answer:** Static mode replaces everything covered by the statement and may remove partitions not in my output. Dynamic replaces only those produced. I prefer an explicit condition in a table format, since it is atomic and visible.

**Trap:** running a one-day backfill in static mode.

**Partition by customer?**

**Strong answer:** No, unless there are few large customers with isolation needs. Otherwise bucket or cluster.

## Links

- Partitioning and Sharding
- Partitioning and Clustering
