# CDC Pipelines

## Summary

A CDC pipeline moves source changes into a target. It must coordinate **snapshot, ordering, deduplication, deletes and checkpoints**.

## Key Concepts

| Stage | Responsibility |
|---|---|
| Snapshot | Load existing data |
| Capture | Read changes from a source position |
| Transport | Preserve keys and ordering needs |
| Apply | Upsert or delete correctly |
| Reconcile | Compare source and target |

- Ordering is often guaranteed only within a key or partition
- Retain source logs longer than expected outages
- Schema changes must move with the data

## Deep Dive

**The database already writes down every change**

To survive a crash, a database records each change in a log before applying it. CDC reads this log. That is why log-based CDC sees updates and deletes, sees every intermediate state, and puts little load on tables. You are not asking the database what changed. You are reading its diary.

**From log to target, and where it can break**

1. The source writes to its log
1. A connector reads from a position and produces events
1. A transport stores and orders them
1. A consumer applies them to a target
1. A checkpoint records how far it got

Each arrow has a failure. The log can be deleted before it is read. The connector can fall behind. The transport can reorder across partitions. The consumer can apply twice. The checkpoint can be ahead of the data.

**The snapshot problem**

CDC begins now, but the table already has data. If you copy the table and then start reading the log, you miss changes made during the copy. If you start the log first and copy afterwards, you receive changes both ways. The solution is to note a log position, take a consistent snapshot, and apply changes after that position, or to use an incremental snapshot algorithm that interleaves small chunks with log events and resolves conflicts by position. Being able to explain this well is a strong signal.

**Ordering**

Two changes to the same row must be applied in order, or the old value wins. Kafka keeps order in a partition, so use the primary key as the message key. Changing the number of partitions moves keys and can break the order across the change. Transactions that touch several tables become events in several topics, so a consumer may see the order line before the order. If consistency across tables matters, you need transaction metadata or a model that tolerates temporary gaps.

**Applying changes**

Deduplicate the batch to the latest position per key, then MERGE, including deletes. Keep the source position in the target and apply only newer ones: this makes repeats harmless. A simple alternative is to append all changes to a history table and derive the current state with a window or a view. Appending is fast, keeps full history and simplifies recovery. Merging gives quick reads. Many teams do both: append to bronze, merge to silver.

**Deletes and tombstones**

A delete event must do something deliberate: remove the row, mark it as deleted, or close a history version. If an analyst needs to count cancelled items, physical removal loses that. If privacy requires erasure, marking is not enough.

**Primary key changes**

If a key changes, CDC usually emits a delete for the old key and an insert for the new one. A consumer that ignores deletes will keep both.

**Schema changes in the flow**

When a column is added, some events have it and others do not. Connectors track schema history so that old log entries can be decoded. Protect that history. Handle additive changes automatically, stop or quarantine on incompatible ones, and test renames before they happen, since they look like a drop and an add.

**The log retention trap**

In PostgreSQL, a replication slot makes the server keep log files until the consumer reads them. If the consumer stops, the disk of the production database fills. In MySQL, the binary log is deleted after its retention, and a consumer that was down too long must start with a new snapshot. Monitor the lag in bytes and time, and alert well before the limit.

**TOAST and partial rows**

Depending on settings, an update event may not contain unchanged large columns, or the previous values. If the consumer writes nulls for missing fields, it destroys data. Learn what your connector sends, and configure the source identity accordingly.

**Prove it**

Compare counts and checksums per key range between source and target at a known position, and insert heartbeat rows to measure end-to-end delay. A connector that reports running may be producing nothing.

**Out-of-order events and position checks**

```python
def apply(events, check_position):
    target = {}
    for position, key, value in events:
        if check_position and key in target and position <= target[key][0]:
            continue
        target[key] = (position, value)
    return {key: value for key, (position, value) in target.items()}

events = [(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro"), (3, "c7", "Lisbon")]
print(apply(events, False), apply([(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro")], False))
print(apply([(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro")], True))
```

**Output:** {'c7': 'Lisbon'} {'c7': 'Faro'}, then {'c7': 'Lisbon'}. Without a position check, the older value can win.

## AWS and GCP

| Part | AWS | GCP |
|---|---|---|
| Capture | DMS, Debezium on MSK Connect | Datastream, Debezium |
| Transport | MSK, Kinesis | Pub/Sub, Managed Service for Apache Kafka |
| Apply | Glue, EMR, Redshift | Dataflow, BigQuery |
| Monitor | CloudWatch, DMS metrics | Cloud Monitoring, Datastream metrics |

## Examples

**Python: apply changes and checkpoint together**

```python
import sqlite3

events = [(1, "I", 1, "Porto"), (2, "U", 1, "Lisbon"), (2, "U", 1, "Lisbon"), (3, "I", 2, "Faro"), (4, "D", 1, None)]
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
db.execute("CREATE TABLE state (position INTEGER)")
db.execute("INSERT INTO state VALUES (0)")
for position, operation, key, city in events:
    with db:
        if position <= db.execute("SELECT position FROM state").fetchone()[0]:
            continue
        if operation == "D":
            db.execute("DELETE FROM customers WHERE id = ?", (key,))
        else:
            db.execute("INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", (key, city))
        db.execute("UPDATE state SET position = ?", (position,))
print(db.execute("SELECT * FROM customers").fetchall(), db.execute("SELECT position FROM state").fetchone()[0])
db.close()
```

**Output:** [(2, 'Faro')] 4

**SQL: compact changes before applying**

```sql
CREATE TABLE changes (position INTEGER, id INTEGER, op TEXT, city TEXT);
INSERT INTO changes VALUES (1, 1, 'I', 'Porto'), (2, 1, 'U', 'Lisbon'), (3, 2, 'I', 'Faro'), (4, 2, 'D', NULL);
SELECT id, op, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY position DESC) AS rn FROM changes
) AS x WHERE rn = 1 ORDER BY id;
```

**Result:** 1 U Lisbon, 2 D null

**Python: snapshot plus later changes**

```python
snapshot_position = 10
target = {1: "Porto", 2: "Faro"}
changes = [(9, 1, "Old"), (11, 1, "Lisbon"), (12, 3, "Braga")]
for position, key, value in changes:
    if position > snapshot_position:
        target[key] = value
print(target)
```

**Output:** {1: 'Lisbon', 2: 'Faro', 3: 'Braga'}

**SQL: reconcile source and target**

```sql
CREATE TABLE source_customers (id INTEGER, city TEXT);
CREATE TABLE target_customers (id INTEGER, city TEXT);
INSERT INTO source_customers VALUES (1, 'Lisbon'), (2, 'Faro');
INSERT INTO target_customers VALUES (1, 'Lisbon'), (2, 'Braga');
SELECT * FROM source_customers EXCEPT SELECT * FROM target_customers;
```

**Result:** (2, Faro)

**Warehouse: apply latest changes**

```text
MERGE INTO customers AS t
USING latest_changes AS s
ON t.id = s.id
WHEN MATCHED AND s.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET city = s.city
WHEN NOT MATCHED AND s.op <> 'D' THEN INSERT (id, city) VALUES (s.id, s.city);
```

## Common Pitfalls

- Starting the stream without coordinating the snapshot
- Applying older events after newer ones
- Ignoring tombstones
- Letting source log retention expire

## Interview Questions

**1. How do you avoid gaps when starting CDC?**

Record a log position, take a coordinated snapshot, then apply later changes.

**2. How do you recover?**

Restart from an atomic checkpoint, replay safely and reconcile.

**3. Why reconcile CDC?**

Because delivery and status alone do not prove source and target match.

## Interview Answers in Depth

**How does log-based CDC work, and why use it?**

**Strong answer:** It reads the database's transaction log, so it captures inserts, updates and deletes in commit order with little load. It gives low latency and intermediate states. The costs are operations, log retention, schema handling and ordering. I use it when polling cannot see deletes or is too slow or heavy.

**Follow-up: how do you start without losing changes?** A coordinated snapshot and log position, then apply later changes with position checks.

**Trap:** describing triggers or polling as the same thing.

**Your CDC consumer was down for three days. What are the risks?**

**Strong answer:** For PostgreSQL, the slot may have kept logs and filled the disk. For others, the log may have expired, so I need a new snapshot. I check source disk first, then the available position, estimate catch-up time, limit the rate so the target survives, and reconcile after. I add alerts on lag relative to retention.

**How do you keep the target correct with duplicates and reordering?**

**Strong answer:** Key by primary key to keep per-row order, keep the source position per row, apply only newer positions, deduplicate batches, handle deletes explicitly, and reconcile periodically.

## Links

- Change Data Capture
- Kafka Connect
