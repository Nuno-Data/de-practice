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

## Deep Dive

**What Databricks adds to open Delta**

Predictive optimization for maintenance, liquid clustering with automatic key choice, Photon-accelerated merge, deletion vectors by default on many new tables, row-level concurrency, Unity Catalog permissions, lineage, sharing, and undrop. Open Delta gives the format. Know which is which, because a migration away keeps the format and loses the extras.

**Managed is the default advice**

Managed tables: Unity Catalog decides the path, maintenance can be automatic, DROP removes the data after a recovery period. External: you own the path, useful when other systems write there or the location must be fixed. Accessing a managed table's path directly bypasses permissions, and is refused under proper configuration.

**CDC with MERGE, correct version**

Deduplicate by key and sequence, then: matched and delete and newer: delete. Matched and newer: update. Not matched and not delete: insert. The last condition is often forgotten: a delete for a key that does not exist is inserted as a row of nulls. And if a delete arrives before an older insert, the row returns, unless you keep tombstones. Declarative AUTO CDC handles the sequence for you. Excellent interview material.

**Row-level concurrency**

Two merges that change different rows in the same file conflicted in the past. With deletion vectors and row tracking the engine can resolve many. Not all: overlapping rows still conflict, and complex conditions may read too much. Design by partition or cluster key anyway.

**Change data feed as a pipeline**

Silver with CDF enabled, gold reads changes since the last version, finds affected groups, recomputes them. Keep the version in a checkpoint. If VACUUM removed the files of older changes the reader fails, so consumers must be quicker than retention.

**Constraints and expectations**

NOT NULL and CHECK reject the complete write: one bad row fails the batch. Primary and foreign keys are informational, they help the optimizer and BI tools. Use quarantine for expected bad data, and constraints for what must never happen.

**Generated and identity columns**

Identity columns give unique growing numbers with gaps, and they force serialized writes, which limits concurrency. Hash keys avoid that. Generated columns derive partitions or values.

**Clones**

Shallow clone: metadata copy pointing at the source's files, instant, for tests. If the source vacuums, the clone may break, except where the platform protects it. Deep clone copies data, can be updated incrementally, good for backup or another region.

**Sharing**

Delta Sharing gives other organizations live read access to tables, through short-lived links, also without Databricks. Better than copying files every night. Control by recipient, expiry and audit.

**Reading the history**

DESCRIBE HISTORY shows operation, user, job, metrics like numTargetRowsUpdated and numTargetFilesAdded. A merge of 100 rows that rewrote 5,000 files explains a slow pipeline in one line. Look there first.

**Iceberg beside Delta**

Databricks also supports managed Iceberg tables, and Delta tables readable as Iceberg. The choice today is less dramatic than before. Decide by which external engines must write.

**The forgotten condition: a delete for an unknown key**

```sql
CREATE OR REPLACE TABLE t1 (id INTEGER, city VARCHAR, seq INTEGER);
INSERT INTO t1 VALUES (1, 'Porto', 1);
CREATE OR REPLACE TABLE t2 AS SELECT * FROM t1;
CREATE OR REPLACE TABLE ch AS SELECT * FROM (VALUES (1, 'Faro', 2, 'U'), (9, NULL, 2, 'D')) AS t(id, city, seq, op);
MERGE INTO t1 USING ch ON t1.id = ch.id WHEN MATCHED AND ch.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET city = ch.city, seq = ch.seq
WHEN NOT MATCHED THEN INSERT VALUES (ch.id, ch.city, ch.seq);
MERGE INTO t2 USING ch ON t2.id = ch.id WHEN MATCHED AND ch.op = 'D' AND ch.seq > t2.seq THEN DELETE
WHEN MATCHED AND ch.seq > t2.seq THEN UPDATE SET city = ch.city, seq = ch.seq
WHEN NOT MATCHED AND ch.op <> 'D' THEN INSERT VALUES (ch.id, ch.city, ch.seq);
SELECT (SELECT COUNT(*) FROM t1) AS wrong, (SELECT COUNT(*) FROM t2) AS correct;
```

**Result:** 2 and 1. The first version inserted a row for the deleted key 9.

**Find wasteful merges in history metrics**

```python
history = [("merge", 100, 5000), ("merge", 80_000, 40), ("append", 10_000, 3)]
print([(op, files / rows) for op, rows, files in history if op == "merge" and files > rows])
```

**Output:** [('merge', 50.0)]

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

## Interview Answers in Depth

**How do you apply CDC to a Delta table?**

**Strong answer:** Ordered deduplication per key, MERGE with sequence conditions for update and delete, no insert of unknown deletes, protection against old events with tombstones if disorder is possible, and a reconciliation. Or AUTO CDC, which implements sequence logic and Type 1 or 2.

**Follow-up: how do you keep the merge fast?** Cluster by key, limit the target, small source, deletion vectors.

**Managed or external tables?**

**Strong answer:** Managed by default, for governance and maintenance. External if another system owns the path or lifecycle. I remember that DROP behaves differently.

**Trap:** assuming that primary keys are enforced.

**How do you give a partner access to a table?**

**Strong answer:** Delta Sharing with a view or filtered table, recipient identity, expiry, audit, and contractual limits. No exported credentials.

## Links

- Delta Lake
- MERGE and Upserts
