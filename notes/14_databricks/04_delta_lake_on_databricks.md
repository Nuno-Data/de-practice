# Delta Lake on Databricks

## Summary

Delta tables on Databricks combine data files, a transaction log and managed platform features. Use **MERGE, constraints, history and maintenance** deliberately.

## Key Concepts

| Feature | Use |
|---|---|
| Managed table | Platform manages storage lifecycle |
| External table | Data lifecycle is separate |
| MERGE | Apply keyed changes |
| CHECK constraint | Reject invalid rows |
| Time travel | Read retained versions |
| Change data feed | Read row changes when enabled |

- Dropping managed and external tables has different effects
- Retention and maintenance control available history

## AWS and GCP

| Storage | AWS | GCP |
|---|---|---|
| Table data | S3 | Cloud Storage |
| Governance | Unity Catalog | Unity Catalog |

## Examples

**Python: real Delta merge**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2], "status": ["new", "paid"]}))
    changes = pa.table({"id": [1, 3], "status": ["paid", "new"]})
    (
        DeltaTable(folder)
        .merge(changes, "t.id = s.id", source_alias="s", target_alias="t")
        .when_matched_update_all()
        .when_not_matched_insert_all()
        .execute()
    )
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["status"]) for row in rows))
```

**Output:** [(1, 'paid'), (2, 'paid'), (3, 'new')]

**Python: enforce a Delta constraint**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1], "total": [20]}))
    DeltaTable(folder).alter.add_constraint({"nonnegative": "total >= 0"})
    try:
        write_deltalake(folder, pa.table({"id": [2], "total": [-1]}), mode="append")
    except Exception:
        print("rejected", DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)
```

**Output:** rejected 1

**Databricks SQL: create and inspect**

```text
CREATE TABLE main.sales.orders (
    order_id BIGINT,
    order_date DATE,
    total DECIMAL(12, 2)
) USING DELTA;

ALTER TABLE main.sales.orders ADD CONSTRAINT nonnegative_total CHECK (total >= 0);
DESCRIBE HISTORY main.sales.orders;
SELECT * FROM main.sales.orders VERSION AS OF 3;
```

## Common Pitfalls

- Merging duplicate keys
- Assuming time travel is permanent
- Dropping a managed table without checking lifecycle

## Interview Questions

**1. Managed or external table?**

Managed tables give the platform control of data lifecycle. External data has a separate lifecycle.

**2. What does a CHECK constraint do?**

Rejects rows that fail its rule.

**3. How do you make MERGE deterministic?**

Deduplicate the source to one row per target key.

## Links

- Delta Lake
- MERGE and Upserts
