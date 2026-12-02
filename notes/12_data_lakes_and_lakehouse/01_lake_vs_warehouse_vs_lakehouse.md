# Lake vs Warehouse vs Lakehouse

## Summary

A **data lake** stores many kinds of files, a **warehouse** manages analytical tables, and a **lakehouse** adds table management and governance to lake storage.

## Key Concepts

| Aspect | Lake | Warehouse | Lakehouse |
|---|---|---|---|
| Storage | Files and objects | Managed tables | Open table files |
| Schema | Often applied on read | Usually applied on write | Managed table schema |
| Transactions | Not from files alone | Yes | Through the table format |
| Engines | Many | Usually platform-led | Several compatible engines |
| Main risk | Data swamp | Cost or lock-in | Compatibility and maintenance |

- The categories overlap, and one company may use all three
- Open files do not guarantee that every engine supports every feature

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Lake | S3 | Cloud Storage |
| Warehouse | Redshift | BigQuery |
| Lakehouse | S3, Iceberg, Glue, Athena | Cloud Storage, Lakehouse (formerly BigLake), BigQuery |

## Examples

**SQL: query files without loading a table**

```python
import duckdb, tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(pa.table({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]}), path)
    with duckdb.connect() as db:
        print(db.execute("SELECT city, SUM(total) FROM read_parquet(?) GROUP BY city ORDER BY city", [str(path)]).fetchall())
```

**Output:** [('Lisbon', 20), ('Porto', 80)]

**Python: files alone can show a partial write**

```python
published = ["part-1", "part-2"]
new_files = ["part-1", "part-2", "part-3"]
print(len(published), len(published + new_files[2:]))
```

**Output:** 2 3. Without a table commit, readers may see a set that is still changing.

**Python: choose from needs**

```python
def choose(open_engines, managed_bi, unstructured):
    if unstructured and not managed_bi:
        return "lake"
    if open_engines:
        return "lakehouse"
    return "warehouse"

print(choose(False, True, False), choose(True, True, False), choose(False, False, True))
```

**Output:** warehouse lakehouse lake. Use this as a discussion aid, not a universal rule.

## Common Pitfalls

- Calling an unmanaged folder a lakehouse
- Copying the same data into every platform
- Assuming open formats remove all lock-in
- Ignoring catalogs and governance

## Interview Questions

**1. Lake or lakehouse?**

A lake stores files. A lakehouse adds reliable table management and governance.

**2. Is a warehouse obsolete?**

No. It remains a strong choice for managed analytics.

**3. What makes a lakehouse reliable?**

Table commits, schemas, catalogs, quality, access control and maintenance.

## Links

- What a Data Warehouse Is
- Open Table Formats Overview
