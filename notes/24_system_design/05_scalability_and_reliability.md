# Scalability and Reliability

## Summary

Scalable systems **grow by adding resources** (horizontal scaling, partitioning), and reliable systems **keep producing correct data despite failures** (retries, idempotency, replication, monitoring). For data platforms, reliability also means data quality and the ability to reprocess.

## Key Concepts

| Technique | Purpose |
|---|---|
| Partitioning | Spread data and work across machines by key or time |
| Horizontal scaling | Add workers instead of bigger machines |
| Back-pressure and buffering | Queues absorb peaks between producers and consumers |
| Idempotent writes | Reruns do not create duplicates |
| Retries with backoff | Survive transient errors |
| Dead-letter queues | Isolate bad records without stopping the pipeline |
| Replication | Survive machine or zone failures |
| Checkpoints | Resume streaming jobs after failure |
| Replayable sources | Reprocess history after bugs (Kafka retention, raw zone) |

**Reliability targets**

- SLI: measured indicator, for example freshness or success rate
- SLO: target, for example 99 percent of days ready by 07:00
- RPO: how much data can be lost, RTO: how long recovery may take

**Failure modes to discuss**

- Source down or slow, schema change, duplicate or late data, skewed keys, full disks, region outage, bad deployment

## Deep Dive

**Scaling data systems**

Data systems scale mostly by partitioning: split data and work by time or key so many machines work in parallel. Time partitioning suits append-heavy data and makes reprocessing a day cheap. Key partitioning (hash of customer ID) spreads load and keeps related records together for joins and ordering. The enemy is skew: one key or day much larger than others, so one worker does most of the work. Mitigations: salting hot keys, splitting large partitions, and adaptive query execution.

**Decoupling with buffers**

Queues and logs between stages absorb peaks and let producers and consumers scale independently. If consumers fall behind, lag grows instead of the system failing, and autoscaling or catch-up processing restores it. Back-pressure in stream processors slows sources when sinks cannot keep up. Monitoring lag is therefore central.

**Reliability for data means correctness too**

A pipeline that runs on time but produces wrong numbers is not reliable. Reliability includes freshness, completeness, accuracy and consistency, measured with SLIs: share of days the marts were ready by 07:00, share of tests passing, row count differences against sources. SLOs set targets, and error budgets balance new features against stability work.

**Designing for failure**

Assume every component fails sometimes. Retries with exponential backoff and jitter handle transient errors; idempotency makes retries safe; checkpoints let streaming jobs resume; dead-letter queues keep bad records from blocking good ones; circuit breakers stop hammering a failing API. Timeouts everywhere, because a hung call is worse than a failed one. Keep raw data immutable so any output can be rebuilt.

**Replayability**

The single most valuable reliability property for data: if logic was wrong, rerun it on the original inputs. Keep raw data (lake zone or log retention) long enough, make transformations deterministic for a given input and logic version, and design outputs to be overwritten by partition. Then a bug becomes a backfill instead of a permanent data loss.

**Redundancy and recovery**

Managed services replicate across zones; multi-region designs add cost and complexity, justified by RPO and RTO requirements. For analytics, a common pragmatic choice: data replicated to a second region (storage replication, dataset copies), infrastructure as code to recreate compute there, and a tested runbook, rather than active-active pipelines.

**Observability**

Metrics (run durations, row counts, lag, error rates), logs with run IDs and partition keys, lineage to find downstream impact, and data quality results in one place. Alerts must be actionable, routed to owners, and tuned to avoid fatigue. Track incidents and their causes to invest where failures really come from.

**Testing reliability**

Chaos tests for pipelines: kill workers mid-run, delay a source, inject duplicates and late data, fill a disk in staging. Verify the pipeline recovers and outputs stay correct. Practice backfills before you need them.

**Skew: one hot key dominates**

```python
from collections import Counter
from zlib import crc32

keys = ["c1"] * 9000 + [f"c{i}" for i in range(2, 1002)]
load = Counter(crc32(k.encode()) % 8 for k in keys)
salted = Counter((crc32(k.encode()) + (i % 8 if k == "c1" else 0)) % 8 for i, k in enumerate(keys))
print(round(max(load.values()) / (len(keys) / 8), 1), round(max(salted.values()) / (len(keys) / 8), 1))
```

**Output:** 7.3 1.0. Without salting the busiest worker gets 7.3 times an even share of the work; salting the hot key spreads it almost perfectly.

**Replay rebuilds a wrong output**

```sql
CREATE TABLE raw AS SELECT * FROM (VALUES (DATE '2026-12-01', 100.0), (DATE '2026-12-01', 50.0), (DATE '2026-12-02', 80.0)) AS t(day, gross);
CREATE TABLE daily AS SELECT day, SUM(gross) * 1.23 AS net FROM raw GROUP BY day;
CREATE OR REPLACE TABLE daily AS SELECT day, round(SUM(gross) / 1.23, 2) AS net FROM raw GROUP BY day;
SELECT * FROM daily ORDER BY day;
```

**Result:** 121.95 and 65.04. The first logic multiplied by tax instead of dividing; because raw data was kept, the output is simply rebuilt.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Multi-zone by default | S3, DynamoDB, MSK across zones | Cloud Storage, BigQuery, Pub/Sub regional |
| Cross-region recovery | S3 replication, Aurora Global Database | Dual-region buckets, BigQuery cross-region replication |
| Dead-letter queues | SQS, Kinesis failure destinations | Pub/Sub dead-letter topics |

## Examples

**Python: retries with exponential backoff and jitter**

```python
import random

random.seed(1)
delays = [round(min(60, 2 ** attempt) * random.uniform(0.5, 1.0), 1) for attempt in range(1, 6)]
print(delays)
```

**Output:** [1.1, 3.7, 7.1, 10.0, 23.9]. The ceilings grow as 2, 4, 8, 16, 32 seconds, and each delay is shortened randomly so clients do not retry at the same moment.

**Python: availability of components in a chain**

```python
components = {"source db": 0.999, "ingestion": 0.995, "warehouse": 0.999, "orchestrator": 0.99}
total = 1.0
for a in components.values():
    total *= a
print(round(total * 100, 2), round((1 - total) * 365, 1))
```

**Output:** 98.31 6.2. Chained dependencies multiply: about six bad days a year unless runs retry and catch up.

**SQL: idempotent load by partition**

```sql
CREATE TABLE fact AS SELECT * FROM (VALUES (DATE '2026-12-01', 1, 10), (DATE '2026-12-02', 2, 20)) AS t(day, id, amount);
DELETE FROM fact WHERE day = DATE '2026-12-02';
INSERT INTO fact VALUES (DATE '2026-12-02', 2, 20);
DELETE FROM fact WHERE day = DATE '2026-12-02';
INSERT INTO fact VALUES (DATE '2026-12-02', 2, 20);
SELECT COUNT(*) FROM fact;
```

**Result:** 2. Running the same day twice replaces it instead of duplicating it.

## Common Pitfalls

- Retries without idempotency, which create duplicates
- No raw copy of source data, so bugs cannot be reprocessed
- Single-zone or single-instance components on the critical path
- Alerts on job failure but not on late or wrong data

## Interview Questions

**1. How do you make a pipeline safe to rerun?**

Idempotent writes: overwrite partitions or MERGE on keys, deterministic logic, and no side effects without deduplication.

**2. What is back-pressure?**

Slowing or buffering producers when consumers cannot keep up, so the system degrades instead of failing.

**3. What are RPO and RTO?**

Maximum acceptable data loss and maximum acceptable recovery time.

## Interview Answers in Depth

**How do you make a data platform reliable?**

**Strong answer:** Define SLOs for freshness and correctness, keep immutable raw data for replay, make every step idempotent and partitioned, use retries with backoff, dead-letter handling and checkpoints, test data quality with blocking gates, monitor freshness, volume, lag and failures with owned alerts, and practice backfills and recovery.

**Follow-up: what about a region outage?** Replicate critical data to a second region and recreate compute with infrastructure as code, according to RPO and RTO.

**A Spark job is slow because one task takes hours. Why?**

**Strong answer:** Skew: one key has most of the data. Salt the key, broadcast the small side, or let adaptive execution split skewed partitions.

**Why are retries dangerous?**

**Strong answer:** Without idempotency they duplicate data or side effects.

**Trap:** promising exactly-once everywhere without explaining how.

## Links

- Idempotency and Reprocessing
- Monitoring, Alerting and SLAs
