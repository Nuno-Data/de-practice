# Design: Real-Time Event Pipeline

## Summary

Typical prompt: **ingest clickstream or IoT events at high volume and provide near-real-time metrics plus a complete historical store**. The answer centers on a durable event log, a stream processor with event-time windows and watermarks, idempotent sinks, and a lake or warehouse for history.

## Key Concepts

| Component | Choice | Notes |
|---|---|---|
| Producers | SDKs, collectors | Batch and compress, retries, schema |
| Event log | Kafka, Kinesis, Pub/Sub | Partition by key, retention for replay |
| Schema | Schema registry with Avro or Protobuf | Compatibility rules |
| Stream processing | Flink, Spark Structured Streaming, Dataflow | Event time, watermarks, state, checkpoints |
| Real-time serving | ClickHouse, Druid, Pinot, or the warehouse | Low-latency aggregates |
| History | Lakehouse tables or warehouse | Compacted files, partitioned by date |
| Dead letters | Separate topic | Bad records kept for inspection |

**Correctness topics**

- Duplicates: event IDs and idempotent or transactional sinks
- Late events: watermarks plus allowed lateness, corrections in batch
- Ordering: only within a partition, choose keys accordingly
- Exactly-once: end to end only with cooperating source, processor and sink

## Deep Dive

**A model answer**

Requirements: mobile and web clickstream, 300 million events per day, peak 20,000 per second; live dashboard of active users and conversions per minute with under 30 seconds of delay; full history for analysts; events can arrive minutes or hours late from offline phones; duplicates from client retries.

**Collection**

SDKs batch and compress events, add an event ID, event time and schema version, and send them to a collector API (or directly to the log through a managed endpoint). The collector validates, enriches with server time and geo, and writes to the log. A schema registry enforces compatible evolution.

**The log**

Kafka, Kinesis or Pub/Sub with retention for replay (days in the log, long-term in the lake). Partition by user or session ID so one user's events stay ordered; check that no key is too hot. Size partitions from peak throughput and consumer speed with headroom.

**Stream processing**

A Flink (or Spark Structured Streaming, or Dataflow) job reads events, deduplicates by event ID with state and a time-to-live, assigns event-time windows (one-minute tumbling for active users, session windows for sessions), uses watermarks (for example 2 minutes) to decide when windows are complete, and emits updates for late events within allowed lateness. Events later than that go to a side output for batch correction. Checkpoints to durable storage allow recovery with exactly-once state.

**Sinks**

Real-time aggregates to a serving store (ClickHouse, Druid, Pinot, or a warehouse with streaming ingestion if latency allows), using idempotent upserts keyed by window and dimensions. Raw events to the lakehouse as Iceberg or Delta tables partitioned by event date, written in larger files and compacted. Bad records to a dead-letter topic with error reasons.

**Batch correction**

A daily batch job recomputes yesterday's metrics from the complete raw table, including very late events, and replaces the streaming results: a pragmatic Lambda-like pattern, or Kappa if the streaming job itself is replayed from the log.

**Operations**

Monitor consumer lag, end-to-end latency, watermark delay, dead-letter rates, checkpoint durations and state size. Autoscale consumers on lag. Deploy new job versions with savepoints and compatibility checks. Replay from the log or the lake after bugs.

**Cost**

Streaming runs continuously, so right-size parallelism, use compacted file writes, and pre-aggregate before the serving store. Keep raw events in the log only as long as replay needs.

**Watermark decides when a window closes**

```python
from datetime import datetime, timedelta

window_end = datetime(2026, 12, 4, 10, 1)
max_delay = timedelta(minutes=2)
arrivals = [datetime(2026, 12, 4, 10, 2, 30), datetime(2026, 12, 4, 10, 3, 5)]
for max_event_time in arrivals:
    watermark = max_event_time - max_delay
    print(watermark.time(), "window 10:00-10:01 closed" if watermark >= window_end else "still open")
```

**Output:** 10:00:30 still open / 10:01:05 window 10:00-10:01 closed. The window is emitted once the watermark passes its end; later events count as late.

**Session windows**

```python
gap = 30 * 60
times = [0, 300, 1200, 4000, 4100, 9000]
sessions, start, last = [], times[0], times[0]
for t in times[1:]:
    if t - last > gap:
        sessions.append((start, last))
        start = t
    last = t
sessions.append((start, last))
print(len(sessions), sessions)
```

**Output:** 3 [(0, 1200), (4000, 4100), (9000, 9000)]. A gap of more than 30 minutes of inactivity starts a new session.

## AWS and GCP

| Component | AWS | GCP |
|---|---|---|
| Event log | Kinesis Data Streams, MSK | Pub/Sub, Managed Service for Apache Kafka |
| Processing | Managed Service for Apache Flink | Dataflow |
| Sink | S3 tables, Redshift streaming ingestion | BigQuery Storage Write API, BigQuery subscriptions |

## Examples

**Python: tumbling windows by event time with a watermark**

```python
events = [("2026-12-04 10:00:05", 1), ("2026-12-04 10:00:58", 1), ("2026-12-04 10:01:10", 1), ("2026-12-04 10:00:40", 1)]
from collections import Counter
counts = Counter(ts[:16] for ts, _ in events)
watermark = "2026-12-04 10:01:10"
late_allowed_minute = "2026-12-04 10:00"
print(dict(counts), "late event still accepted:", "2026-12-04 10:00:40"[:16] >= late_allowed_minute)
```

**Output:** {'2026-12-04 10:00': 3, '2026-12-04 10:01': 1} late event still accepted: True. The 10:00:40 event arrived after 10:01:10 but is counted in its own window.

**Python: deduplication by event ID**

```python
seen, out = set(), []
for event_id, value in [("e1", 5), ("e2", 3), ("e1", 5), ("e3", 7)]:
    if event_id not in seen:
        seen.add(event_id)
        out.append(value)
print(sum(out))
```

**Output:** 15. The retried event e1 is counted once. In production the seen set lives in state with a time limit.

## Common Pitfalls

- Using processing time when the business needs event time
- Unbounded state from deduplication without expiry
- Hot partitions from skewed keys
- No replay plan when processing logic has a bug

## Interview Questions

**1. How do you handle late events?**

Event-time windows with watermarks and allowed lateness, updates to results, and a batch correction path for very late data.

**2. How do you avoid duplicates?**

Producer idempotence, event IDs, deduplication in state, and idempotent or transactional sinks.

**3. How do you reprocess after a bug?**

Replay from the log retention or the raw lake copy into new outputs, then switch.

## Interview Answers in Depth

**Design a pipeline for real-time active users with late and duplicate events.**

**Strong answer:** Events with IDs and event times go to a partitioned log; a stateful stream job deduplicates by ID with expiring state, aggregates in event-time windows with watermarks and allowed lateness, writes idempotent upserts to a low-latency store, and raw events go to lakehouse tables. A daily batch recomputes from raw for final numbers. Monitor lag, latency and watermarks.

**Follow-up: the job has a bug for six hours.** Fix, then replay from the log or lake into a new output, verify, and switch.

**Why event time instead of processing time?**

**Strong answer:** Business questions are about when things happened; processing time mixes in delays and outages.

**How do you guarantee exactly-once?**

**Strong answer:** Checkpointed state plus idempotent or transactional sinks; end to end it also needs deduplication of source retries.

**Trap:** forgetting that the dashboard may change as late events arrive.

## Links

- Event Time, Processing Time and Watermarks
- Delivery Semantics
