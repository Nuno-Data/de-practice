# Delta Lake

## Summary

Delta Lake adds an **ordered transaction log** over data files. It supports commits, schema checks, row changes and earlier table versions.

## Key Concepts

| Feature | Purpose |
|---|---|
| _delta_log | Records commits |
| Checkpoint | Speeds log reading |
| Schema enforcement | Rejects incompatible writes |
| MERGE | Updates and inserts by key |
| OPTIMIZE | Improves file layout |
| VACUUM | Removes eligible old files |

- Table features can require compatible readers and writers
- Vacuum can remove files needed for older versions

## AWS and GCP

| Use | AWS | GCP |
|---|---|---|
| Spark | EMR, Glue | Managed Service for Apache Spark |
| Python | S3-compatible delta-rs setup | Cloud Storage-compatible delta-rs setup |
| Managed Databricks | Databricks on AWS | Databricks on GCP |

## Examples

**Python: append and read a version**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    current, old = DeltaTable(folder), DeltaTable(folder, version=0)
    print(current.version(), current.to_pyarrow_table(engine="datafusion").num_rows, old.to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 1 2 1

**Python: merge changes**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2], "city": ["Porto", "Faro"]}))
    changes = pa.table({"id": [2, 3], "city": ["Braga", "Lisbon"]})
    table = DeltaTable(folder)
    (
        table.merge(changes, predicate="t.id = s.id", source_alias="s", target_alias="t")
        .when_matched_update_all()
        .when_not_matched_insert_all()
        .execute()
    )
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))
```

**Output:** [(1, 'Porto'), (2, 'Braga'), (3, 'Lisbon')]

**Python: reject a wrong schema**

```python
import tempfile
import pyarrow as pa
from deltalake import write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    try:
        write_deltalake(folder, pa.table({"other": ["x"]}), mode="append")
    except Exception:
        print("rejected")
```

**Output:** rejected

**Python: add a nullable column deliberately**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2], "city": ["Porto"]}), mode="append", schema_mode="merge")
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))
```

**Output:** [(1, None), (2, 'Porto')]

**Spark SQL**

```text
MERGE INTO lake.orders AS t
USING changes AS s
ON t.id = s.id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

SELECT * FROM lake.orders VERSION AS OF 3;
```

## Common Pitfalls

- Running vacuum without considering history and readers
- Merging duplicate source keys
- Allowing automatic schema changes everywhere
- Editing Parquet or log files directly

## Interview Questions

**1. What is the Delta log?**

The ordered record of table changes and active files.

**2. What does schema enforcement do?**

It rejects writes that do not match allowed table rules.

**3. What can vacuum break?**

Access to older versions or readers that still need removed files.

## Links

- Delta Lake on Databricks
- MERGE and Upserts
