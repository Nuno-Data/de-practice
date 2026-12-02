# Kafka Connect

## Summary

Kafka Connect moves data through configurable **source and sink connectors**. It manages workers, tasks, offsets and common operational concerns.

## Key Concepts

| Component | Purpose |
|---|---|
| Source connector | External system to Kafka |
| Sink connector | Kafka to external system |
| Worker | Runs connector tasks |
| Task | Unit of parallel work |
| Converter | Serializes keys and values |
| SMT | Small record transformation |
| Dead-letter topic | Stores eligible failed sink records |

- A connector has its own delivery guarantees
- Configuration, offsets and status need protected internal topics in distributed mode

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Connect | MSK Connect | Kafka Connect in Managed Service for Apache Kafka |
| Database CDC | Debezium on MSK Connect | Debezium in a supported environment |
| Warehouse sink | Redshift or S3 connector | BigQuery connector |

## Examples

**Python: source connector idea**

```python
rows = [{"id": 1, "city": "Porto"}, {"id": 2, "city": "Lisbon"}]
position, topic = 0, []
for row in rows:
    if row["id"] > position:
        topic.append((str(row["id"]), row))
        position = row["id"]
print(len(topic), position)
```

**Output:** 2 2. Production must store progress durably and handle changes.

**Python: sink retry and upsert**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
for batch in [[(1, "Porto"), (2, "Lisbon")], [(1, "Porto"), (2, "Lisbon")]]:
    with db:
        db.executemany("INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", batch)
print(db.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
db.close()
```

**Output:** 2

**Python: a small record transformation**

```python
record = {"id": 1, "email": "ana@example.com", "city": "Porto"}
clean = {key: value for key, value in record.items() if key != "email"}
print({**clean, "source": "crm"})
```

**Output:** {'id': 1, 'city': 'Porto', 'source': 'crm'}

**Python: route bad records**

```python
good, dead = [], []
for record in [{"id": 1}, {"name": "missing id"}]:
    (good if isinstance(record.get("id"), int) else dead).append(record)
print(len(good), len(dead))
```

**Output:** 1 1

**Debezium PostgreSQL configuration (shortened)**

```text
{
  "name": "orders-source",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "database",
    "database.user": "${secrets:orders/user}",
    "database.password": "${secrets:orders/password}",
    "database.dbname": "shop",
    "topic.prefix": "shop",
    "table.include.list": "public.orders",
    "plugin.name": "pgoutput"
  }
}
```

The secret syntax depends on the configured provider. Do not put credentials in the file.

## Common Pitfalls

- Storing passwords in connector configuration
- Adding tasks beyond useful source or sink parallelism
- Ignoring failed tasks
- Performing complex business logic in SMTs

## Interview Questions

**1. Source or sink connector?**

A source writes into Kafka. A sink writes from Kafka.

**2. What is an SMT?**

A lightweight transformation applied to records by Connect.

**3. How do you make a sink reliable?**

Use idempotent writes, suitable commits, retries, quarantine and reconciliation.

## Links

- CDC Pipelines
- Change Data Capture
