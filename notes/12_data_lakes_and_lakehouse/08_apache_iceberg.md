# Apache Iceberg

## Summary

Apache Iceberg manages analytical tables through **metadata, snapshots and manifests**. Its specification is designed for use by different engines.

## Key Concepts

| Component | Purpose |
|---|---|
| Catalog | Finds current table metadata |
| Metadata file | Schema, partitions and snapshots |
| Manifest list | Manifests in a snapshot |
| Manifest | Data or delete files and statistics |
| Data file | Table rows |

- Field IDs support safer schema changes
- Hidden partitioning keeps physical layout out of most queries
- Engine support varies by Iceberg version and feature

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed tables | S3 Tables | BigQuery managed Iceberg and Lakehouse tables |
| Catalog | Glue Data Catalog and Iceberg endpoint | Lakehouse runtime catalog REST endpoint |
| Engines | Athena, EMR, Redshift | BigQuery, Managed Service for Apache Spark |

The GCP Iceberg table types differ in which engines can write. Check the exact type.

## Examples

**Python: create, append and filter**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import GreaterThan

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2], "total": [20, 80]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    table.append(data)
    print(table.scan(row_filter=GreaterThan("total", 50)).to_arrow().to_pylist())
```

**Output:** [{'id': 2, 'total': 80}]

**Python: evolve a schema**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.types import StringType

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    table = catalog.create_table("demo.customers", schema=pa.schema([("id", pa.int64())]))
    table.append(pa.table({"id": [1]}))
    with table.update_schema() as update:
        update.add_column("city", StringType())
    table.append(pa.table({"id": [2], "city": ["Porto"]}))
    print(sorted(table.scan().to_arrow().to_pylist(), key=lambda row: row["id"]))
```

**Output:** customer 1 has a null city, and customer 2 has Porto.

**Python: read an earlier snapshot**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1]})
    table = catalog.create_table("demo.events", schema=data.schema)
    table.append(data)
    first = table.current_snapshot().snapshot_id
    table.append(pa.table({"id": [2]}))
    print(table.scan(snapshot_id=first).to_arrow().num_rows, table.scan().to_arrow().num_rows)
```

**Output:** 1 2

**Athena: create a table**

```text
CREATE TABLE analytics.orders (
    id bigint,
    ordered_at timestamp
)
PARTITIONED BY (day(ordered_at))
LOCATION 's3://my-bucket/orders/'
TBLPROPERTIES ('table_type' = 'ICEBERG');
```

## Common Pitfalls

- Dropping metadata files manually
- Assuming every engine can write every table
- Ignoring snapshot and orphan-file maintenance
- Mixing catalogs for one table unsafely

## Interview Questions

**1. What is an Iceberg snapshot?**

A complete logical table state.

**2. What is a manifest?**

Metadata that lists files and statistics.

**3. Why use field IDs?**

They help track columns through renames and evolution.

## Links

- Folder Layout and Partitioning
- Catalogs and Metastores
