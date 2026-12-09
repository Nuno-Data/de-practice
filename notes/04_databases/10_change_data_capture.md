# Change Data Capture

## Summary

Change Data Capture, or **CDC**, identifies inserts, updates and deletes and sends them to other systems. It supports incremental and near-real-time data movement.

## Key Concepts

| Method | Advantage | Limitation |
|---|---|---|
| Log-based | Low query load and captures deletes | Needs log access and retention |
| Trigger-based | Flexible | Adds work to transactions |
| Timestamp polling | Simple | Can miss deletes and in-between versions |
| Snapshot comparison | Works without source changes | Can be expensive |

- A pipeline commonly takes an **initial snapshot**, then reads changes from a coordinated position
- Events need a key, operation, position, schema and event time
- Deletes may be represented by tombstones

## Deep Dive

**From state to changes**

A table shows the current state. The log shows each change that led to it. CDC turns the second into data that others can use. It gives low delay, deletes, intermediate changes, and small load on the source. It also ties you to the internal tables of an application, which is the hidden price.

**Four ways, compared**

| Method | Deletes | Load on source | Weakness |
|---|---|---|---|
| Timestamp query | No | Medium | Missed and intermediate changes |
| Triggers | Yes | High, in the transaction | Maintenance |
| Snapshot comparison | Yes | High | Slow, large |
| Log based | Yes | Low | Setup, log retention |

Log based is usually best for important tables. Timestamp queries are fine for small ones with good discipline. Do not be dogmatic.

**Why timestamps miss rows**

A transaction sets updated_at at 10:00:00 and commits at 10:00:05. Your job at 10:00:03 reads until 10:00:03 and does not see it, as it is uncommitted. The next job begins at 10:00:03 and the row says 10:00:00. It is never read. Use an overlap window longer than the longest transaction, and merge by key. Many teams discover this after a year.

**Anatomy of a change event**

Operation, key, before and after images, position in the log, commit time, transaction and schema version. Position gives order. The before image may be missing unless the source is configured for it. Large unchanged values may be left out, so null and not included must be distinguished, or you overwrite good data with null.

**Snapshot plus stream**

The first load needs existing rows, and changes happen during it. Take a consistent snapshot at a known log position and then apply changes after it. Newer methods read chunks with low and high watermarks in the log while streaming, so they can pause and need no long lock. Either way the rule is: for each key, the change with the higher position wins.

**Applying changes**

Deduplicate per key, keep the last by position, then merge: delete, update or insert. Store the applied position per row and ignore older changes, so a replay is harmless. If two changes of the same key are in one batch and you do not reduce them first, many MERGE implementations fail or give unpredictable results.

**Deletes, three kinds**

Soft delete in the source appears as an update. A hard delete appears as a delete event. In Kafka, a tombstone, a message with null value, lets compaction remove the key. In the target you may mark rows as deleted, remove them, or keep history. Deletion for privacy must also reach raw events, history and downstream copies.

**Order and partitions**

Order is guaranteed per partition, so use the primary key as message key. If the key itself changes, it becomes a delete and an insert in two partitions. Tables arrive independently: an order may come before its customer. Design joins to tolerate this, or use transaction metadata.

**Schema changes**

A new column should flow through. A renamed one is a removed and an added one. A type change may break consumers. Use a registry, alert on change, and agree with the source team. Better: ask the team to publish intentional events through an outbox. Then you consume a contract instead of their private tables.

**Operational risks**

Log retention shorter than an outage means a new snapshot. A stopped consumer can fill the source's disk. A bulk update of 50 million rows becomes 50 million events. Failover may lose or repeat positions. Plan capacity for catching up, and test re-snapshot of one table.

**How to know it is right**

Compare counts and checksums per range at a common position, regularly. CDC that is silently wrong looks exactly like CDC that works. Monitor lag, event rate, last event per table, errors and unapplied deletes. A heartbeat table in the source proves that the path is alive although no business change occurs.

**Out-of-order and repeated changes**

```python
def apply(target, events):
    for key, pos, op, value in events:
        if pos <= target.get(key, (0, None))[0]:
            continue
        target[key] = (pos, None if op == "d" else value)
    return {k: v for k, (_, v) in target.items() if v is not None}

events = [(1, 10, "c", "Ana"), (2, 11, "c", "Rui"), (1, 12, "u", "Ana M"), (2, 13, "d", None)]
print(apply({}, events))
print(apply({}, events + events[:2]), apply({}, events[::-1]))
```

**Output:** {1: 'Ana M'} in all three cases: normal, replayed and reversed. Keeping the deleted key with its position is what makes it safe.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Database CDC | DMS | Datastream |
| Native integration | Zero-ETL integrations for supported sources | Datastream to BigQuery |
| NoSQL changes | DynamoDB Streams | Firestore triggers, Bigtable change streams |
| Open-source CDC | Debezium with MSK | Debezium with Managed Service for Apache Kafka |

## Examples

**Trigger-based CDC (SQLite)**

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE changes (seq INTEGER PRIMARY KEY, op TEXT, customer_id INTEGER, city TEXT);
CREATE TRIGGER customer_insert AFTER INSERT ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('I', NEW.id, NEW.city);
END;
CREATE TRIGGER customer_update AFTER UPDATE ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('U', NEW.id, NEW.city);
END;
CREATE TRIGGER customer_delete AFTER DELETE ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('D', OLD.id, OLD.city);
END;
INSERT INTO customers VALUES (1, 'Porto');
UPDATE customers SET city = 'Lisbon' WHERE id = 1;
DELETE FROM customers WHERE id = 1;
SELECT seq, op, city FROM changes ORDER BY seq;
```

**Result:** I Porto, U Lisbon, D Lisbon

**Python: apply events idempotently**

```python
events = [
    (1, "I", 1, "Porto"), (2, "U", 1, "Lisbon"),
    (2, "U", 1, "Lisbon"), (3, "I", 2, "Faro"), (4, "D", 1, None),
]
target, last_position = {}, 0
for position, operation, key, value in events:
    if position <= last_position:
        continue
    if operation == "D":
        target.pop(key, None)
    else:
        target[key] = value
    last_position = position
print(target, last_position)
```

**Output:** {2: 'Faro'} 4. Store the target change and position atomically in production.

**SQL: keep only the final change per key**

```sql
CREATE TABLE staged_changes (position INTEGER, id INTEGER, op TEXT, city TEXT);
INSERT INTO staged_changes VALUES (1, 1, 'I', 'Porto'), (2, 1, 'U', 'Lisbon'), (3, 2, 'I', 'Faro'), (4, 2, 'D', NULL);
SELECT id, op, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY position DESC) AS rn
    FROM staged_changes
) AS x WHERE rn = 1 ORDER BY id;
```

**Result:** 1 U Lisbon, and 2 D null

**Typical event (simplified)**

```text
{"op": "u", "before": {"id": 1, "city": "Porto"}, "after": {"id": 1, "city": "Lisbon"}, "source": {"lsn": 42}}
```

## Common Pitfalls

- Losing source logs before the consumer reads them
- Saving a position before its data
- Ignoring deletes or schema changes
- Assuming events are globally ordered across partitions
- Letting an unused replication slot retain logs

## Interview Questions

**1. Why prefer log-based CDC?**

It captures committed changes and deletes with limited query load.

**2. How do you avoid duplicates?**

Use event positions, stable keys and atomic checkpointing.

**3. How do you start CDC without gaps?**

Coordinate an initial snapshot with a log position, then stream from that position.

## Interview Answers in Depth

**How would you replicate a PostgreSQL database into a warehouse?**

**Strong answer:** Log-based CDC with a consistent initial snapshot, events keyed by primary key, raw change storage, then a merge of the latest change per key with the log position. I handle deletes, schema changes and reconciliation, monitor lag and slot size, and plan a re-snapshot. For small tables a daily full copy may be simpler.

**Trap:** SELECT WHERE updated_at > last_run with no overlap and no deletes.

**How do you handle duplicates and out-of-order events?**

**Strong answer:** The log position or version decides. I keep the applied position per key, ignore older ones, keep deletions as markers for long enough, and make merges idempotent.

**Follow-up: can I use the event time?** Clocks may tie or go back, so the log position is better.

**CDC or outbox?**

**Strong answer:** CDC on tables is quick and needs no application change, but exposes the internal schema and gives row changes without business meaning. An outbox gives intentional events in the same transaction and a contract, but needs development. CDC can read the outbox table, which combines them.

## Links

- CDC Pipelines
- Kafka Connect
