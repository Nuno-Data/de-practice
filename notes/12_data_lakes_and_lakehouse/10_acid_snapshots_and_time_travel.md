# ACID, Snapshots and Time Travel

## Summary

Table formats publish changes through **committed table states**. Snapshots support consistent reads and time travel while their required files remain available.

## Key Concepts

| Concept | Meaning |
|---|---|
| Atomic commit | Readers see old or new state |
| Snapshot | Logical version |
| Optimistic concurrency | Detects conflicting commits |
| Time travel | Reads earlier state |
| Rollback | Makes an earlier state current |
| Retention | Limits available history |

- Table transactions may cover one table rather than many
- Time travel is not a replacement for tested backup and recovery

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Iceberg snapshots | S3 Tables, Glue, Athena, EMR | Lakehouse, BigQuery, Spark according to table type |
| Object versions | S3 Versioning | Cloud Storage Object Versioning |
| Recovery controls | Backups, replication and retention | Backups, replication and retention |

## Examples

**Python: audit Delta history**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    table = DeltaTable(folder)
    print(table.version(), len(list(table.history())))
```

**Output:** 1 2

**Python: restore a Delta version**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [99]}), mode="overwrite")
    table = DeltaTable(folder)
    table.restore(0)
    print(DeltaTable(folder).version(), DeltaTable(folder).to_pyarrow_table(engine="datafusion")["id"].to_pylist())
```

**Output:** 2 [1]. Restore creates a new version.

**Python: detect a concurrent change (simulation)**

```python
class Table:
    version = 1

    def commit(self, expected):
        if expected != self.version:
            return "conflict"
        self.version += 1
        return "committed"

table = Table()
print(table.commit(1), table.commit(1))
```

**Output:** committed conflict

**Python: an old reader keeps its snapshot**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    reader = DeltaTable(folder)
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    print(reader.version(), DeltaTable(folder).version())
```

**Output:** 0 1

## Common Pitfalls

- Assuming history lasts forever
- Using time travel as the only backup
- Expecting one table commit to cover other tables
- Retrying a conflict without rechecking the change

## Interview Questions

**1. What is snapshot isolation?**

A reader uses a consistent snapshot while other commits occur.

**2. Time travel or backup?**

Time travel uses retained table files. A backup should survive broader loss.

**3. How do writers resolve conflicts?**

Reload current state, decide whether the change is still valid, and retry safely.

## Links

- ACID and Transactions
- Retention and Deletion
