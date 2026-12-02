# Open Table Formats Overview

## Summary

Open table formats add **metadata, snapshots and transactional changes** to data files. Delta Lake, Iceberg and Hudi share goals but use different designs and support.

## Key Concepts

| Feature | Delta Lake | Iceberg | Hudi |
|---|---|---|---|
| Metadata | Transaction log | Metadata and manifests | Timeline and metadata |
| Snapshot history | Yes | Yes | Yes |
| Row changes | Yes | Yes | Yes |
| Schema evolution | Yes | Yes | Yes |
| Distinct focus | Delta ecosystem | Multi-engine tables | Upserts and incremental processing |

- The catalog, table format and query engine are separate choices
- Check reader and writer feature compatibility
- Use one committed writer path for each table unless concurrency is supported

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Iceberg | S3 Tables, Glue, Athena, EMR | Lakehouse, BigQuery, Spark |
| Delta | EMR, Glue and compatible engines | Spark and supported BigQuery access |
| Hudi | EMR and Glue | Spark in a compatible environment |

## Examples

**Python: a tiny table log**

```python
commits = [{"add": ["a.parquet"]}, {"add": ["b.parquet"]}, {"add": ["c.parquet"], "remove": ["a.parquet"]}]

def files(version):
    active = set()
    for commit in commits[:version + 1]:
        active |= set(commit.get("add", []))
        active -= set(commit.get("remove", []))
    return sorted(active)

print(files(0), files(2))
```

**Output:** ['a.parquet'] ['b.parquet', 'c.parquet']

**Python: a Delta table is data plus a log**

```python
import tempfile
import pyarrow as pa
from deltalake import write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    root = Path(folder)
    print(len(list(root.glob("*.parquet"))), [path.name for path in (root / "_delta_log").glob("*.json")])
```

**Output:** 1 data file and 00000000000000000000.json

**Python: an Iceberg table points to snapshots**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    table.append(data)
    table.append(data)
    print(len(table.metadata.snapshots), table.scan().to_arrow().num_rows)
```

**Output:** 2 4

## Common Pitfalls

- Comparing formats without checking engine support
- Mixing writers with incompatible features
- Editing table files directly
- Assuming a data format is also a catalog

## Interview Questions

**1. Parquet or Iceberg?**

Parquet stores data files. Iceberg manages a table over files.

**2. Delta, Iceberg or Hudi?**

Test engine support, writes, interoperability, maintenance and team fit.

**3. Why does metadata matter?**

It defines schema, active files, history and table changes.

## Links

- File Formats: CSV, JSON, Avro, Parquet, ORC
- Catalogs and Metastores
