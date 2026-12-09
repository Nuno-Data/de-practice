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

## Deep Dive

**The real difference is boundedness**

A batch has an end. You know when you have all the input, so you can sort, count and publish a final answer. A stream has no end. You must decide when to answer although more data may come. All special streaming ideas, such as windows, watermarks, triggers and state, exist to answer one question: when is it complete enough?

**Two clocks**

Event time is when something happened. Processing time is when you handled it. A phone in airplane mode sends events three hours later. If you group by processing time, the 9 o'clock sale appears at noon, and results change when you replay. If you group by event time, results are stable, but you must wait for late events. Batch has the same problem: a file for Monday contains Sunday's late sales. Batch only hides it, because people assume the file is complete.

**Latency is a chain**

Source delay, capture interval, queue, processing, publication, dashboard refresh and human reaction add up. A streaming pipeline into a dashboard that refreshes hourly delivers hourly data. Find the slowest part before making any other part faster. Also ask about the percentile: an average of two seconds may hide one minute at peak, when the result matters most.

**The spectrum**

| Style | Typical delay | Typical use |
|---|---|---|
| Daily batch | Hours | Finance, reporting |
| Micro-batch | Minutes | Operations dashboards |
| Streaming | Seconds | Alerts, personalization |
| Request time | Milliseconds | Fraud decision in a purchase |

The last one is not a pipeline at all: the application asks a service. Many requests for real time are satisfied by micro-batches of five minutes, at a fraction of the effort.

**What streaming costs**

A job that runs all day must survive deployments, schema changes, restarts and bad messages while data continues to arrive. State grows and must be limited, saved and restored. Testing must include order and time. Someone must be reachable at night. A batch job that fails at 2 a.m. can be repeated at 8. A stream that is stopped accumulates a backlog and has a retention limit, after which data is lost.

**Catching up**

Suppose 1,000 events arrive per second and you can process 1,500. After a two-hour outage the backlog is 7.2 million. Your spare capacity is 500 per second, so recovery takes four hours. If you could process only 1,100, it would take 20 hours. Capacity must cover the normal load and recovery. Interviewers like this calculation because it shows operational thinking.

**Exactly once, carefully**

The network can always lose an acknowledgment. The sender does not know whether the message arrived, so it either risks losing it or risks sending twice. Systems that promise exactly once combine replay, saved state and atomic or idempotent writes so that the effect is as if each event counted once. The promise ends at the system's border. An email sent by your function may still be sent twice. Say exactly-once effect, and name the mechanism.

**Ordering**

Order is normally kept only within a partition. Choose the key so that events that must stay in order share one, for example the account. A global order needs a single partition, which limits throughput. A very active key creates a hot partition.

**Reprocessing**

With a batch you run it again. With a stream you replay from the log, which requires retention, deterministic code and a way to write the corrected output without mixing it with the live one. A common practice is to write to a new table, catch up, compare, and then switch.

**Unified thinking**

Batch is a special case of a stream with a known end. Modern engines use the same API for both. The best design often uses both: a stream for quick, provisional values and a batch that corrects them, with clear labels on which number is final.

**Event time and processing time**

```sql
WITH e(event_at, arrived_at, total) AS (VALUES
  (TIMESTAMP '2026-01-01 09:10', TIMESTAMP '2026-01-01 09:10', 10),
  (TIMESTAMP '2026-01-01 09:50', TIMESTAMP '2026-01-01 12:05', 20),
  (TIMESTAMP '2026-01-01 12:01', TIMESTAMP '2026-01-01 12:01', 5))
SELECT 'event' AS clock, hour(event_at) AS h, SUM(total) AS total FROM e GROUP BY ALL
UNION ALL
SELECT 'arrival', hour(arrived_at), SUM(total) FROM e GROUP BY ALL
ORDER BY clock, h;
```

**Result:** By arrival: 9 has 10 and 12 has 25. By event: 9 has 30 and 12 has 5.

**How long does recovery take?**

```python
def recovery_hours(arrival, capacity, outage_hours):
    return round(arrival * outage_hours / (capacity - arrival), 1)

print(recovery_hours(1000, 1500, 2), recovery_hours(1000, 1100, 2))
```

**Output:** 4.0 20.0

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

## Interview Answers in Depth

**When do you choose streaming over batch?**

**Strong answer:** When an action must happen within seconds or a few minutes and the value justifies continuous operation, or when the source is naturally an event log and several consumers need it. Otherwise I choose batch or micro-batch, because it is simpler to test, repeat and correct. I ask for the required delay from event to decision, not only processing.

**Trap:** saying streaming is more modern.

**How do you handle late data?**

**Strong answer:** I use event time, look at the real delay distribution, choose a watermark that covers most events, and define what happens to later ones: update the result, store for correction, or drop and count. In batch I reprocess a window of recent days. I tell users when a number becomes final.

**Follow-up: what does a longer watermark cost?** More state and later final results.

**Explain at most once, at least once and exactly once.**

**Strong answer:** At most once may lose, at least once may repeat, exactly once means that each event affects the result once. In practice I use at-least-once delivery with idempotent or transactional writes, and I say where the guarantee ends.

**The consumer lag is growing. What do you do?**

**Strong answer:** Compare arrival and processing rates, see whether one partition or all are behind, check the slowest step, errors, retries and the sink. Then fix the bottleneck or add capacity up to the number of partitions. I watch retention, since data can expire before I catch up.

## Links

- Streaming Fundamentals
- Delivery Semantics
- Batch Ingestion
