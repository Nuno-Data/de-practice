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

## Deep Dive

**Follow a read**

The engine asks the catalog: where is the current metadata of analytics.orders? It reads the metadata file: schema, partition spec, current snapshot. It reads the manifest list, with partition ranges per manifest, and discards most. It reads the remaining manifests, with min and max per data file, and discards most files. Then it reads Parquet, skipping row groups. Nobody lists a directory. Tell this and you show understanding.

**Follow a write**

Write data files, then manifests, then a manifest list, then a new metadata file, then ask the catalog to swap the pointer from the old metadata to mine. If another writer was first, the swap fails. The client reapplies its change on the new state if it does not conflict, reusing data files, and retries. The catalog's compare and swap is the single point of atomicity.

**Field IDs**

Every column has a number, and Parquet files store this number. Rename customer to buyer and old files still work because ID 3 is the same. Drop a column and add another with the same name, and the new one gets a new ID, so old values do not appear. With name-based tables this error is a classic. The example shows it.

**Partition evolution**

The spec has an ID too. Old files keep the old spec, new ones the new. A query is planned per spec. Going from month to day is one metadata change. To speed old months, rewrite them.

**Row-level changes**

Version 1 only copy on write. Version 2 adds delete files: position deletes (file and row number) and equality deletes (a value). Equality deletes are cheap to write, which streaming engines like, and expensive to read, because every row must be compared. Version 3 replaces position deletes by compact deletion vectors, and adds row lineage, variant and default values. Check engine support per version.

**Isolation**

Serializable or snapshot isolation for row-level operations. An overwrite validates that no conflicting files appeared since its starting snapshot. Two appends succeed. Two merges on the same partition may fail and retry.

**Branches and tags**

A tag keeps a snapshot, for example end of quarter. A branch is a line of snapshots: write to an audit branch, test it, fast-forward main. This is write-audit-publish with one table and no copy. A strong point in interviews.

**Maintenance checklist**

Expire snapshots (frees files), rewrite data files (size and sort), rewrite manifests (planning), rewrite delete files, remove orphans (age limit), and limit metadata versions. A streaming table with a commit each minute creates 1,440 snapshots a day. After a month without expiry the metadata file itself is large and every commit rewrites it. That is the usual reason why "Iceberg became slow".

**Metadata tables**

You can query snapshots, files, manifests, partitions and history as tables. Average file size per partition, number of delete files and last commit are a query away. Build your monitoring from them.

**Catalog choice**

Hive metastore, Glue, a REST catalog (Polaris, Unity, Nessie, Lakekeeper and cloud services), JDBC, or a vendor's. REST lets the server control commits, credentials and access, so it is the direction of the ecosystem. Choose one writer authority.

**Migration**

From Hive: snapshot for a test copy of metadata, add files in place, or rewrite with a CTAS. In place is fast and keeps bad file sizes and missing IDs (name mapping is used). Rewrite costs compute and gives clean layout.

**A renamed column keeps its data**

```python
import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.types import StringType

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "c.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1], "city": ["Porto"]})
    table = catalog.create_table("demo.t", schema=data.schema)
    table.append(data)
    with table.update_schema() as u:
        u.rename_column("city", "town")
    with table.update_schema() as u:
        u.add_column("city", StringType())
    print(table.scan().to_arrow().to_pylist(), [(f.field_id, f.name) for f in table.schema().fields])
```

**Output:** [{'id': 1, 'town': 'Porto', 'city': None}] [(1, 'id'), (2, 'town'), (3, 'city')]

**Snapshots and files as data**

```python
import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "c.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = catalog.create_table("demo.t", schema=data.schema)
    for _ in range(3):
        table.append(data)
    files = table.inspect.files()
    print(table.inspect.snapshots().num_rows, files.num_rows, sum(files["record_count"].to_pylist()))
```

**Output:** 3 3 6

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

## Interview Answers in Depth

**Explain how Iceberg plans a query.**

**Strong answer:** Catalog pointer to metadata, current snapshot, manifest list pruned by partition ranges, manifests pruned by column statistics, then selected files and row groups. Planning depends on metadata and not on listing, so it scales.

**Follow-up: planning is slow, why?** Too many snapshots, manifests or small files, or no expiry.

**How does Iceberg evolve schemas safely?**

**Strong answer:** Columns are tracked by ID and not by name or position. Add, drop, rename, reorder and some widenings are metadata changes without rewriting. Type changes outside the rules need a new column and backfill.

**What are equality deletes and why are they controversial?**

**Strong answer:** They say "delete rows where key is X" without locating them. Writing is cheap, reading pays. Regular compaction is required. Version 3 deletion vectors are more efficient for positions.

**Trap:** saying Iceberg is an engine.

## Links

- Folder Layout and Partitioning
- Catalogs and Metastores
