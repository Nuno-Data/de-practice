# Project 5: CDC Pipeline

## Goal

Replicate changes from an **operational Postgres database** into an analytics table using **change data capture**: every insert, update and delete is read from the database log (Debezium or a managed CDC service), sent as change events, and applied to the target with MERGE, while a full **change history** is also kept. The project shows how to load data without stressing the source, how to handle deletes and ordering, and how to start from an initial snapshot.

**Requirements**

- Target tables match the source within 5 minutes
- Deletes in the source are applied (or marked) in the target
- A change history table supports point-in-time questions
- No changes lost or applied twice after restarts

## Architecture

| Step | What happens | Detail |
|---|---|---|
| Source | Postgres with logical replication | wal_level=logical, a replication slot, a publication for the tables |
| Capture | Debezium reads the log | Initial snapshot, then streaming changes with log positions |
| Transport | Kafka topic per table | Key = primary key, so changes to one row stay in order |
| Apply | MERGE into the target table | Latest change per key wins, op = d deletes |
| History | Append every change event | For audits and point-in-time queries |
| Checks | Row counts and checksums against the source | Daily reconciliation |

## Tech Stack

| Part | Local | AWS | GCP |
|---|---|---|---|
| Source | Postgres in Docker | RDS or Aurora Postgres | Cloud SQL or AlloyDB |
| Capture | Debezium with Kafka Connect | DMS or Debezium on MSK Connect | Datastream |
| Transport | Kafka | MSK, Kinesis | Pub/Sub, Managed Kafka |
| Target | DuckDB, Postgres, Delta or Iceberg | Redshift, Iceberg on S3 | BigQuery |

## Steps

1. Run Postgres with logical replication enabled and create sample tables.
1. Run Debezium (Kafka Connect) and check the change event format, including before and after images.
1. Write the apply job: keep the latest event per key in each batch, then MERGE including deletes.
1. Append all events to a history table.
1. Restart the apply job mid-stream and prove that results are the same.
1. Add reconciliation with counts and checksums, and alerts on replication slot lag.

**Python: parse Debezium-style change events**

```python
import json

raw = [
    '{"op": "c", "ts_ms": 1000, "before": null, "after": {"id": 1, "email": "a@example.com", "plan": "basic"}}',
    '{"op": "c", "ts_ms": 1100, "before": null, "after": {"id": 2, "email": "b@example.com", "plan": "pro"}}',
    '{"op": "u", "ts_ms": 1200, "before": {"id": 1, "email": "a@example.com", "plan": "basic"}, "after": {"id": 1, "email": "a@example.com", "plan": "pro"}}',
    '{"op": "d", "ts_ms": 1300, "before": {"id": 2, "email": "b@example.com", "plan": "pro"}, "after": null}'
]
rows = []
for line in raw:
    e = json.loads(line)
    img = e["after"] if e["op"] != "d" else e["before"]
    rows.append((img["id"], e["op"], e["ts_ms"], img["plan"]))
print(rows)
```

**Output:** [(1, 'c', 1000, 'basic'), (2, 'c', 1100, 'pro'), (1, 'u', 1200, 'pro'), (2, 'd', 1300, 'pro')]. For deletes only the before image has the key, so the parser takes it from there.

**SQL: apply the batch with MERGE, including deletes**

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, plan VARCHAR, updated_ms BIGINT);
INSERT INTO customers VALUES (3, 'basic', 500);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'c', 1000, 'basic'), (2, 'c', 1100, 'pro'), (1, 'u', 1200, 'pro'), (2, 'd', 1300, 'pro'), (3, 'u', 1250, 'pro')) AS t(id, op, ts_ms, plan);
MERGE INTO customers t USING (SELECT * FROM changes QUALIFY row_number() OVER (PARTITION BY id ORDER BY ts_ms DESC) = 1) s ON t.id = s.id WHEN MATCHED AND s.op = 'd' THEN DELETE WHEN MATCHED AND s.ts_ms > t.updated_ms THEN UPDATE SET plan = s.plan, updated_ms = s.ts_ms WHEN NOT MATCHED AND s.op <> 'd' THEN INSERT VALUES (s.id, s.plan, s.ts_ms);
SELECT * FROM customers ORDER BY id;
```

**Result:** (1, pro, 1200), (3, pro, 1250). Customer 1 was created and upgraded in the same batch, so only the latest event is applied; customer 2 was created and deleted in the same batch, so it never appears; customer 3 is updated. Replaying the batch gives the same table.

**SQL: point-in-time question from the history table**

```sql
SELECT id, plan FROM changes WHERE ts_ms <= 1150 QUALIFY row_number() OVER (PARTITION BY id ORDER BY ts_ms DESC) = 1 ORDER BY id;
```

**Result:** (1, basic), (2, pro). At time 1150 customer 1 was still on basic and customer 2 still existed.

## Challenges and Lessons

- Replication slots keep WAL until it is read: a stopped consumer can fill the source disk, so monitor slot lag
- Order matters per key: same key, same partition, and compare log positions or timestamps
- Schema changes in the source must flow through the schema registry and the apply job
- The initial snapshot and the streaming phase must connect without gaps or duplicates
- Deletes: decide between hard deletes and soft-delete flags for analytics

## Links

- CDC Pipelines
- MERGE and Upserts
- Kafka Connect
