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

## Links

- Data Catalogs and Metadata
- Access Control: RBAC and ABAC
