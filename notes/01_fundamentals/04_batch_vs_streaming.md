# Batch vs Streaming

## Summary

**Batch** processes a bounded set of data at intervals. **Streaming** processes events continuously as they arrive. Choose the simplest approach that meets the required freshness.

## Key Concepts

| Aspect | Batch | Streaming |
|---|---|---|
| Input | Bounded | Unbounded |
| Latency | Minutes to days | Milliseconds to minutes |
| Complexity | Usually lower | Usually higher |
| Compute | Runs when scheduled | Often always on |
| Recovery | Rerun a batch | Replay events and restore state |
| Good for | Reports, backfills, training | Alerts, fraud, live operations |

- **Micro-batch:** small batches run frequently
- **Event time:** when something happened
- **Processing time:** when the system handled it
- **Watermark:** an estimate of event-time progress, used to handle late data
- **State:** information kept between events, such as a running count

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Batch processing | Glue, EMR, AWS Batch | BigQuery, Managed Service for Apache Spark, Cloud Batch |
| Event stream | Kinesis Data Streams, MSK | Pub/Sub, Managed Service for Apache Kafka |
| Stream processing | Managed Service for Apache Flink, Spark on EMR | Dataflow, Spark |
| Delivery | Amazon Data Firehose | Pub/Sub to BigQuery or Cloud Storage |

## Examples

- **Batch:** calculate payroll each month
- **Batch:** load yesterday's sales each morning
- **Streaming:** flag a suspicious payment before approval
- **Micro-batch:** refresh an operations dashboard every five minutes

**Questions for choosing:**

1. What decision depends on the data?
1. What is the cost of a delay?
1. Can the source provide events?
1. Can the team operate an always-on system?

**SQL: an incremental batch using a watermark**

```sql
CREATE TABLE source_orders (order_id INTEGER, updated_at TEXT);
CREATE TABLE load_state (pipeline TEXT PRIMARY KEY, last_value TEXT);
INSERT INTO source_orders VALUES
    (1, '2026-01-01 09:00'), (2, '2026-01-02 09:00'), (3, '2026-01-03 09:00');
INSERT INTO load_state VALUES ('orders', '2026-01-01 23:59');

SELECT s.*
FROM source_orders AS s
JOIN load_state AS l ON l.pipeline = 'orders'
WHERE s.updated_at > l.last_value
ORDER BY s.updated_at;
```

**Result:** orders 2 and 3. Save the new watermark only after the load succeeds.

**Python: process a stream with deduplication**

```python
def event_stream():
    yield {"id": "a", "amount": 10}
    yield {"id": "b", "amount": 20}
    yield {"id": "a", "amount": 10}

seen, running_total = set(), 0
for event in event_stream():
    if event["id"] in seen:
        continue
    seen.add(event["id"])
    running_total += event["amount"]
    print(event["id"], running_total)
```

**Output:** a 10, then b 30. The repeated event is ignored.

A real stream needs durable, bounded state rather than an ever-growing set in memory.

**Python: count events in five-minute windows**

```python
from collections import Counter
from datetime import datetime

times = ["2026-01-01T10:01", "2026-01-01T10:04", "2026-01-01T10:07"]
counts = Counter()
for value in times:
    t = datetime.fromisoformat(value)
    counts[t.replace(minute=t.minute // 5 * 5)] += 1
for start, count in sorted(counts.items()):
    print(start.strftime("%H:%M"), count)
```

**Output:** 10:00 2, then 10:05 1

## Common Pitfalls

- Saying "real time" without defining a latency target
- Ignoring late, duplicate or out-of-order events
- Assuming exactly-once processing covers every external system
- Choosing streaming when nobody acts on fresh data
- Forgetting how to replay or backfill

## Interview Questions

**1. When would you choose batch?**

When delayed results are acceptable and simplicity and cost matter more.

**2. What is micro-batching?**

Processing small groups of records at short intervals.

**3. Why does event time matter?**

Events may arrive late, so processing time can put them in the wrong result.

**4. How do you handle duplicates?**

Use stable event IDs, deduplication and idempotent writes.

## Links

- Streaming Fundamentals
- Delivery Semantics
- Batch Ingestion
