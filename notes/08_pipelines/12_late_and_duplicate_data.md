# Late and Duplicate Data

## Summary

Late and duplicate records are normal in distributed pipelines. Define **event identity, event time, correction rules and how long to wait**.

## Key Concepts

| Problem | Common handling |
|---|---|
| Exact duplicate | Unique event ID |
| Repeated business update | Version-based upsert |
| Late event | Reopen a window or send a correction |
| Out-of-order update | Compare source version |
| Same event with different content | Quarantine or apply a conflict rule |

- Event time differs from ingestion time
- A lateness limit balances completeness, state and freshness

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Stream handling | Managed Service for Apache Flink | Dataflow |
| Deduplicate storage | DynamoDB conditions | Bigtable or Firestore with careful keys |
| Warehouse correction | Redshift MERGE | BigQuery MERGE |

## Examples

**SQL: remove exact duplicates**

```sql
CREATE TABLE events (event_id TEXT, event_time TEXT, amount REAL, ingested_at TEXT);
INSERT INTO events VALUES ('e1', '2026-01-01', 20, '10:00'), ('e1', '2026-01-01', 20, '10:05'), ('e2', '2026-01-01', 30, '10:06');
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at) AS rn FROM events
)
SELECT COUNT(*), SUM(amount) FROM ranked WHERE rn = 1;
```

**Result:** 2 events totaling 50

**SQL: find conflicting duplicates**

```sql
INSERT INTO events VALUES ('e2', '2026-01-01', 99, '10:07');
SELECT event_id, COUNT(DISTINCT amount) AS versions FROM events
GROUP BY event_id HAVING COUNT(DISTINCT amount) > 1;
```

**Result:** e2 has 2 versions.

**SQL: recompute affected dates**

```sql
CREATE TABLE late_orders (id INTEGER PRIMARY KEY, order_date TEXT, total REAL, ingested_date TEXT);
CREATE TABLE daily_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO late_orders VALUES (1, '2026-01-01', 20, '2026-01-01'), (2, '2026-01-01', 30, '2026-01-03');
INSERT INTO daily_sales VALUES ('2026-01-01', 20);
WITH affected AS (SELECT DISTINCT order_date AS day FROM late_orders WHERE ingested_date = '2026-01-03'),
rebuilt AS (
    SELECT o.order_date AS day, SUM(o.total) AS total
    FROM late_orders AS o JOIN affected AS a ON a.day = o.order_date GROUP BY o.order_date
)
INSERT INTO daily_sales SELECT day, total FROM rebuilt WHERE true
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_sales;
```

**Result:** January 1 changes to 50.

**Python: decide whether an event is late**

```python
from datetime import datetime, timedelta

events = [datetime(2026, 1, 1, 10, 0), datetime(2026, 1, 1, 10, 20), datetime(2026, 1, 1, 10, 5)]
max_seen = datetime.min
decisions = []
for event_time in events:
    watermark = max_seen - timedelta(minutes=10) if max_seen != datetime.min else datetime.min
    decisions.append("late" if event_time < watermark else "accept")
    max_seen = max(max_seen, event_time)
print(decisions)
```

**Output:** ['accept', 'accept', 'late']. This is a simplified watermark.

## Common Pitfalls

- Using ingestion time when business event time is needed
- Deduplicating by too few columns
- Dropping late data without measuring it
- Keeping deduplication state forever

## Interview Questions

**1. How do you deduplicate events?**

Use a stable ID, define conflicts, keep suitable state and make output idempotent.

**2. How do you handle late data?**

Accept within a defined period, correct affected results and record exceptions.

**3. Why keep ingestion time?**

For audit, incremental reads and delay measurement.

## Links

- Batch vs Streaming
- Event Time, Processing Time and Watermarks
