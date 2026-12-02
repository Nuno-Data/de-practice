# OPTIMIZE, VACUUM and Liquid Clustering

## Summary

OPTIMIZE improves table files, VACUUM removes eligible old files, and liquid clustering organizes data by selected keys. Balance **query benefit, maintenance and history**.

## Key Concepts

| Feature | Purpose |
|---|---|
| OPTIMIZE | Compact or cluster files |
| VACUUM | Remove files past retention |
| Liquid clustering | Flexible data organization |
| Predictive optimization | Managed maintenance where enabled |
| Statistics | Help skipping and planning |

- Do not shorten vacuum retention without assessing readers and recovery
- Clustering keys should match common access patterns

## AWS and GCP

| Maintenance | AWS alternative | GCP alternative |
|---|---|---|
| Iceberg tables | S3 Tables, Glue optimizers | Lakehouse or Spark maintenance by table type |
| Warehouse tables | Redshift automatic maintenance | BigQuery managed storage and clustering |

## Examples

**Python: compact a real Delta table**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(6):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    print(before, len(DeltaTable(folder).file_uris()), DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** 6 1 6

**Python: preview vacuum**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="overwrite")
    print(len(DeltaTable(folder).vacuum(dry_run=True)))
```

**Output:** 0 because the old file is within the default retention

**Python: clustering and file skipping**

```python
files = [(1, 100), (101, 200), (201, 300), (301, 400)]
print(sum(high >= 150 and low <= 180 for low, high in files), len(files))
```

**Output:** 1 4

**Databricks SQL**

```text
ALTER TABLE main.sales.orders CLUSTER BY (order_date, customer_id);
OPTIMIZE main.sales.orders;
VACUUM main.sales.orders DRY RUN;
```

## Common Pitfalls

- Vacuuming files still needed
- Optimizing after every small write
- Choosing many unused clustering keys

## Interview Questions

**1. OPTIMIZE or VACUUM?**

OPTIMIZE rewrites useful files. VACUUM removes old eligible files.

**2. What is liquid clustering?**

Flexible organization of table data by clustering keys.

**3. Why preview vacuum?**

To assess what may be removed.

## Links

- The Small Files Problem and Compaction
- Retention and Deletion
