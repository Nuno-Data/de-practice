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

## Links

- CDC Pipelines
- Kafka Connect
