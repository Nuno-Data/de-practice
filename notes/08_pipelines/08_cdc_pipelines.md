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

## Links

- Change Data Capture
- Kafka Connect
