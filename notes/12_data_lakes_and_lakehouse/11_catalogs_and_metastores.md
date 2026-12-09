# Catalogs and Metastores

## Summary

A catalog maps table names to **metadata, locations and governance**. The catalog, storage, table format and engine should have clear responsibilities.

## Key Concepts

| Component | Responsibility |
|---|---|
| Technical catalog | Find table metadata |
| Business catalog | Meaning, ownership and discovery |
| Permission service | Control access |
| Table format | Manage table state |
| Engine | Read, write and compute |

- An Iceberg catalog updates the pointer to current metadata atomically
- A REST catalog provides a common protocol for engines
- Two catalogs should not independently control commits to one table

## Deep Dive

**Two different things share the word**

A technical catalog answers: where is the table and what is its current state? A business catalog answers: what does it mean, who owns it, can I trust it? Products combine them in part. Ask which one is meant in an interview before answering.

**What the technical catalog really does**

Stores names, namespaces, schema, location, and for Iceberg the pointer to the current metadata. The atomic swap of this pointer is the commit. So the catalog is in the write path: if it is down, nobody commits, and usually nobody starts a query. Treat it as a critical service with backup and monitoring.

**From Hive metastore to REST**

The Hive metastore stored partitions in a relational database. Millions of partitions made planning slow, and locks were weak. Iceberg moved the partition information to files. The REST catalog protocol then lets any engine speak with any catalog, with the server handling commits, and giving temporary storage credentials limited to that table. This credential vending closes a hole: earlier an engine with bucket access could ignore table permissions.

**Where is permission enforced?**

If the policy is in the catalog, while users may also read the bucket directly, then the policy is decoration. Choose one: only the engine role can read files, or credentials are given per table and short. Row and column rules must be applied by the engine, so a foreign engine must be trusted or must receive only filtered data. Ask this of every product: what happens if I read the Parquet files directly?

**One writer authority**

Register one Iceberg table in Glue and in another catalog. Engine A commits through Glue, B through the other, from the same previous metadata. Both succeed, and one history loses the other's data. Reading through a synchronized second catalog is possible. Writing must be one.

**External and managed**

Managed: dropping the table deletes the files (perhaps after a retention), and the platform may optimize. External: dropping removes only the entry. Both cause accidents: data lost by one, orphaned and paid storage by the other. Write which one your platform does.

**Namespaces and environments**

catalog.schema.table gives three levels. Use catalogs for environments (dev, prod) and schemas for domains. Never let dev jobs have write rights in prod. Names are referenced by hundreds of queries, so renaming is a migration.

**Discovery that people use**

Description, grain, owner, freshness, quality status, classification, example queries, lineage, popularity. Automate what is technical (schema, lineage, freshness) and ask humans for meaning of the top 50 tables only. A catalog with 10,000 empty descriptions is not read.

**Lineage**

From query logs, dbt or OpenLineage events. Table lineage answers what breaks. Column lineage answers where personal data goes. It misses exports, notebooks and spreadsheets, so treat it as a strong indication.

**Recovery**

If the catalog database is lost, the files remain, but which metadata was current? For Iceberg you can register a table again from the newest metadata file, carefully. Backup the catalog and practice that on one table.

**Two catalogs lose a commit**

```python
start = "meta-5"
pointer = {"glue": start, "other": start}
files = {"meta-5": {"a"}, "meta-6-from-glue": {"a", "b"}, "meta-6-from-other": {"a", "c"}}

def commit(catalog, expected, new):
    if pointer[catalog] != expected:
        return False
    pointer[catalog] = new
    return True

print(commit("glue", start, "meta-6-from-glue"), commit("other", start, "meta-6-from-other"))
print(sorted(files[pointer["glue"]]), sorted(files[pointer["other"]]))
```

**Output:** True True, then ['a', 'b'] ['a', 'c']. Both commits succeed and neither table contains everything.

**Register an existing table again**

```python
import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    def new_catalog(name):
        return SqlCatalog(name, uri="sqlite:///" + (root / (name + ".db")).as_posix(), warehouse="file://" + root.as_posix())
    first = new_catalog("first")
    first.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = first.create_table("demo.t", schema=data.schema)
    table.append(data)
    second = new_catalog("second")
    second.create_namespace("demo")
    again = second.register_table("demo.t", table.metadata_location)
    print(again.scan().to_arrow().num_rows)
```

**Output:** 2. Suitable for recovery, not for two writing catalogs.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Technical catalog | Glue Data Catalog | Lakehouse runtime catalog |
| Iceberg protocol | Glue Iceberg REST endpoint | Lakehouse Iceberg REST catalog endpoint |
| Governance | Lake Formation | Knowledge Catalog, IAM |
| Managed tables | S3 Tables | Lakehouse and BigQuery table types |

Feature support differs. For example, namespace depth and fine-grained access need checking.

## Examples

**Python: a real local Iceberg catalog**

```python
import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("sales")
    catalog.create_table("sales.orders", schema=pa.schema([("id", pa.int64())]))
    print(catalog.list_namespaces(), catalog.list_tables("sales"))
```

**Output:** [('sales',)] [('sales', 'orders')]

**Python: pointer update with compare and swap (simulation)**

```python
catalog = {"sales.orders": "metadata-v1"}

def commit(table, expected, new):
    if catalog[table] != expected:
        return False
    catalog[table] = new
    return True

print(commit("sales.orders", "metadata-v1", "metadata-v2"), commit("sales.orders", "metadata-v1", "metadata-v3"))
```

**Output:** True False

**Python: check catalog completeness**

```python
required = {"owner", "description", "classification", "freshness"}
entry = {"owner": "sales", "description": "One row per order", "classification": "internal"}
print(sorted(required - entry.keys()))
```

**Output:** ['freshness']

**PyIceberg REST configuration**

```text
catalog:
  production:
    type: rest
    uri: https://catalog.example.com
    warehouse: analytics
```

Authentication depends on the catalog. Keep credentials out of this file.

## Common Pitfalls

- Confusing a business catalog with a table commit catalog
- Registering a table without an owner
- Giving storage access that bypasses table policy
- Letting two catalogs update one table independently

## Interview Questions

**1. What does a technical catalog do?**

Maps table identity to metadata and supports table operations.

**2. Catalog or table format?**

The catalog finds and coordinates table metadata. The format defines table state.

**3. Why does atomic pointer update matter?**

It prevents conflicting writers from silently replacing current metadata.

## Interview Answers in Depth

**What is the role of a catalog in a lakehouse?**

**Strong answer:** It maps names to table state, is the atomic commit point for Iceberg, and applies access. Business meaning and lineage may be the same product or another. I choose one commit authority, secure storage behind it, and treat it as critical.

**Follow-up: why does REST matter?** One protocol for many engines, server-side commits and short-lived credentials.

**How do you stop users from bypassing table permissions?**

**Strong answer:** No direct bucket access for users, only engine or catalog-issued credentials limited in path and time, logs on the bucket, and tests that try to read files directly.

**Trap:** believing that a grant in the catalog protects files.

**A table was dropped by mistake. Can you recover?**

**Strong answer:** If external, I register the metadata again. If managed, I use the platform's undrop within its period or versioned objects. I first stop cleanup, then verify the newest metadata and row counts.

## Links

- Data Catalogs and Metadata
- Access Control: RBAC and ABAC
