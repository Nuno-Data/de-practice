# Zones and Medallion Architecture

## Summary

Zones organize data by **quality and purpose**. Medallion names are commonly bronze, silver and gold, but clear contracts matter more than labels.

## Key Concepts

| Zone | Purpose | Example |
|---|---|---|
| Bronze | Preserve source data and metadata | Raw orders |
| Silver | Clean, deduplicate and integrate | Valid orders |
| Gold | Business-ready | Daily revenue |
| Quarantine | Failed records | Missing key |

- Raw data still needs access controls
- A dataset should move forward only after its checks pass

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Bronze | S3 or Iceberg | Cloud Storage or Iceberg |
| Silver | Glue, EMR, Athena | Managed Service for Apache Spark, BigQuery |
| Gold | Redshift, Athena | BigQuery |
| Governance | Lake Formation, Glue | Knowledge Catalog, IAM |

## Examples

**Python: bronze, silver and gold with Delta**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    raw = [{"id": 1, "city": " Porto ", "total": "50"}, {"id": 1, "city": "Porto", "total": "50"}, {"id": 2, "city": "Lisbon", "total": "bad"}]
    write_deltalake(str(root / "bronze"), pa.Table.from_pylist(raw))
    good, quarantine = {}, []
    for row in DeltaTable(str(root / "bronze")).to_pyarrow_table(engine="datafusion").to_pylist():
        try:
            good[row["id"]] = {"id": row["id"], "city": row["city"].strip(), "total": float(row["total"])}
        except ValueError:
            quarantine.append(row)
    write_deltalake(str(root / "silver"), pa.Table.from_pylist(list(good.values())))
    silver = DeltaTable(str(root / "silver")).to_pyarrow_table(engine="datafusion")
    gold = {"orders": silver.num_rows, "revenue": sum(silver["total"].to_pylist())}
    print(gold, len(quarantine))
```

**Output:** {'orders': 1, 'revenue': 50.0} 1

**SQL: reconcile movement**

```sql
CREATE TABLE layer_counts AS SELECT * FROM (VALUES ('bronze', 3), ('silver', 1), ('quarantine', 1), ('duplicate', 1)) AS t(layer, row_count);
SELECT (SELECT row_count FROM layer_counts WHERE layer = 'bronze')
    = (SELECT SUM(row_count) FROM layer_counts WHERE layer <> 'bronze') AS balanced;
```

**Result:** true

**Python: gate publication**

```python
checks = {"unique_id": True, "valid_total": True, "fresh": False}
print("publish" if all(checks.values()) else "hold", [name for name, passed in checks.items() if not passed])
```

**Output:** hold ['fresh']

## Common Pitfalls

- Creating three copies with no useful difference
- Letting users query bronze by default
- Losing source identifiers
- Promoting data before checks

## Interview Questions

**1. What is medallion architecture?**

A layered approach that improves data from source form to business use.

**2. What belongs in bronze?**

Source data plus ingestion and lineage metadata.

**3. Does every pipeline need three layers?**

No. Use layers when they provide clear value.

## Links

- Warehouse Architecture and Layers
- Data Quality Dimensions
