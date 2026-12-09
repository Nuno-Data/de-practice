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

## Deep Dive

**Each letter on files**

Atomic: one metadata switch. Consistent: schema and constraints are checked, business rules are yours. Isolated: readers use one snapshot, writers are checked for conflicts. Durable: the object store. Being able to say the mechanism for each letter is what separates understanding from a slogan.

**Snapshot isolation for readers**

A query that started at 10:00 reads the list of files from 10:00, though three commits happen. It is never blocked and never mixed. Cost: those files must exist until it ends. So the minimum retention is longer than your longest reader. A 26-hour training job with retention of 24 hours fails near its end.

**Two tables are two snapshots**

A report that reads orders at 10:00:01 and payments at 10:00:05 may see a payment without its order. Solve with one consistent publication: a batch ID present in both, a common view switch, pinned versions recorded by the pipeline, or a catalog with multi-table transactions.

**Optimistic concurrency with numbers**

Assume each commit takes 5 seconds between reading and committing, and conflicts happen when two overlap on the same files. With one writer per minute conflicts are rare. With 30 writers per minute nearly every one overlaps some other, retries create more overlap, and throughput collapses. Remedies: one writer, separate partitions, longer batches, append then merge in one job.

**Which operations conflict**

Append with append: no. Append with delete on a condition: depends on isolation and whether new rows match. Merge with merge on same files: yes. Compaction with merge on same files: usually. Schema change with anything: often. Draw this table in an interview.

**Write skew**

Snapshot isolation allows two transactions that read the same state and write different files, where together they break a rule: two jobs each see quota left and insert different rows. Serializable isolation detects that the read set changed. Formats offer options, at the price of more conflicts.

**Time travel uses**

Compare before and after a bad deployment. Reproduce a model's training data (store the version with the model). Recover deleted rows. Debug "what did the report see yesterday?". Not for: long archive, legal retention, or disaster recovery, since the same storage and the same administrators can delete it all.

**Rollback is also a commit**

Restoring version 12 on top of 15 creates 16 with the content of 12. Versions 13 to 15 remain in history. But downstream consumers already read the bad data and may have copied it, and streaming readers may see the restore as a change. A rollback needs a list of consumers.

**Retention arithmetic**

A 2 TB table where 10 percent of the data is rewritten daily keeps 0.2 TB per day. 30 days adds 6 TB, three times the table. 7 days add 1.4 TB. Choose from recovery needs: how long until somebody notices an error? If 10 days, then 7 is too short.

**Privacy deletion**

Deleting a row creates a version without it. Earlier versions, branches, tags, clones, replicas, backups and object versions still contain it. The end date of deletion is the retention of the slowest one. Document this number.

**Named versions**

Keep tags for month end, and expire the rest. Cheaper and clearer than infinite history.

**Retained storage**

```python
def retained_tb(table_tb, rewritten_share, days):
    return round(table_tb * rewritten_share * days, 1)

print(retained_tb(2, 0.10, 30), retained_tb(2, 0.10, 7))
```

**Output:** 6.0 1.4

**Restore is a new version**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2]}))
    write_deltalake(folder, pa.table({"id": [99]}), mode="overwrite")
    DeltaTable(folder).restore(0)
    table = DeltaTable(folder)
    old = DeltaTable(folder, version=1)
    rows = table.to_pyarrow_table(engine="datafusion")["id"].to_pylist()
    print(table.version(), sorted(rows), old.to_pyarrow_table(engine="datafusion")["id"].to_pylist())
```

**Output:** 2 [1, 2] [99]. The bad version 1 remains in history.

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

## Interview Answers in Depth

**How can files on object storage be ACID?**

**Strong answer:** Immutable data files plus one atomic metadata switch, snapshot reads, optimistic conflict detection, and durable storage. Business consistency stays with my checks, and the normal scope is one table.

**Follow-up: two tables together?** Catalog transactions if available, otherwise versions recorded and published as a set.

**A job deleted 30 percent of a table yesterday. What do you do?**

**Strong answer:** Stop writers and cleanup jobs first, so files are not removed. Find the version before from history, compare, restore the table or only the missing rows if good changes came after. Check consumers, add a guard on change volume, and note how close retention was.

**Trap:** running maintenance while recovering.

**Is time travel a backup?**

**Strong answer:** No. It shares storage, permissions and retention with the table. Backup needs separation, independent retention and a tested restore.

## Links

- ACID and Transactions
- Retention and Deletion
