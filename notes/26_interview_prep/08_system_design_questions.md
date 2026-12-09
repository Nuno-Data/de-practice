# System Design Questions

## Overview

Data system design rounds give an open problem ("design a clickstream analytics platform") and 45 to 60 minutes. They test **requirements gathering, estimation, an end-to-end architecture, depth on hard parts, trade-offs and operations**. Use the same six-step framework every time and practice aloud with a timer: most candidates fail on time management and on never going deep anywhere.

| Step | Minutes | What to say or draw |
|---|---|---|
| 1. Clarify | 5 to 8 | Consumers, sources, volume, freshness, correctness, history, security |
| 2. Estimate | 3 to 5 | Events per second at peak, GB per day, storage per year |
| 3. High-level design | 10 | Sources, ingestion, raw storage, processing, serving, orchestration |
| 4. Deep dives | 15 to 20 | Two or three hard parts, each with options and a choice |
| 5. Operations | 5 to 8 | Monitoring, quality, failures, backfills, security, cost |
| 6. Wrap up | 2 | Summary, trade-offs, what changes at 10 times the scale |

**Common questions**

- Clickstream analytics for a website with 10 million daily users
- Real-time fraud detection or real-time dashboard
- Data platform for an e-commerce company
- CDC replication from many databases into a lakehouse
- Multi-tenant analytics for a SaaS product
- Metrics and logging pipeline
- Feature store for machine learning

**Deep-dive topics to prepare**

- Exactly-once and deduplication
- Late and out-of-order events
- Schema evolution and data contracts
- Skewed keys and hot partitions
- Backfills and reprocessing
- PII, deletion requests and access control
- Serving low-latency queries

## Questions

1. Design a clickstream analytics platform for 10 million daily users.
1. Design a pipeline that shows sales on a dashboard within one minute.
1. How do you replicate 200 database tables into a lake with history?
1. How would you design multi-tenant analytics so customers only see their data?
1. How do you handle a GDPR deletion request in a lakehouse?
1. What changes if volume grows ten times?

## Answers

**1. Clickstream analytics for 10 million daily users.**

**Strong answer:** Clarify: product analytics dashboards updated hourly, some real-time counters, 2 years of history, PII in user IDs and IPs. Estimate: 10 million users times 50 events is 500 million events a day, about 6,000 per second on average and 30,000 at peak, about 0.5 TB raw JSON a day and roughly 30 TB of Parquet a year. Design: a collector API writes to Kafka (or Kinesis, Pub/Sub) keyed by user ID; a streaming job validates against a schema, deduplicates by event ID, and writes Iceberg tables partitioned by event date in the lake; invalid events go to a dead-letter topic. Hourly batch jobs build sessions and aggregates with dbt or Spark into a warehouse or lakehouse SQL engine for BI. Deep dives: late events (event-time partitions and reprocessing the last 3 days), bot filtering, and sessionization. Operations: lag, freshness and volume alerts, data tests, IP truncation and pseudonymized IDs, cost via partitioning and lifecycle rules.

**Python: the estimate said out loud**

```python
users, events_per_user, kb = 10_000_000, 50, 1.0
per_day = users * events_per_user
avg = per_day / 86_400
raw_tb = per_day * kb / 1024**3
print(per_day, round(avg), round(avg * 5), round(raw_tb, 2), round(raw_tb / 6 * 365, 1))
```

**Output:** 500000000 5787 28935 0.47 28.3. About 6,000 events per second, 29,000 at peak, half a terabyte a day, about 28 TB of Parquet a year with 6 times compression.

**2. Sales on a dashboard within one minute.**

**Strong answer:** CDC from the orders database (Debezium or a managed CDC service) into Kafka, a stream processor aggregating revenue per minute by event time with a watermark, and writing to a low-latency store (a real-time OLAP database or a warehouse table with streaming inserts). Keep the daily batch as the source of truth and reconcile both every day. Only the metric that needs one minute goes through the streaming path.

**3. Replicating 200 tables.**

**Strong answer:** Log-based CDC per database into Kafka topics per table, with a schema registry; a generic, configuration-driven job applies changes with MERGE into Iceberg or Delta tables and also keeps an append-only change history table. Initial snapshots are taken consistently with the log position. Handle deletes, schema changes (additive automatically, breaking ones alerted) and ordering per primary key.

**4. Multi-tenant analytics.**

**Strong answer:** Choose isolation by risk and size: shared tables with tenant_id and row-level security for many small tenants, separate schemas or datasets for large or regulated tenants. Enforce access in the platform (row access policies, authorized views), not only in the application, and test that one tenant can never see another's rows. Track cost per tenant for pricing.

**5. GDPR deletion in a lakehouse.**

**Strong answer:** Keep a mapping from user to pseudonymous ID so PII lives in few tables, delete or overwrite rows with MERGE or DELETE in the table format, then expire old snapshots and vacuum files so the data is physically removed within the legal deadline, and log the request. Backups and downstream copies need the same process.

**6. Ten times the volume.**

**Strong answer:** Revisit the estimate: more partitions and consumers for the stream, compaction and clustering for the larger tables, incremental processing everywhere, and maybe moving a SQL step to Spark. Keep what still works and change only the bottlenecks.

## Mistakes to Avoid

- Drawing tools before asking a single question
- No numbers, or designing for the wrong scale
- Never going deep on any part
- Forgetting failures, data quality, security and cost
- Running out of time before operations and wrap up

## Practice Log

| Date | Case | Time used | Weakest step | Next step |
|---|---|---|---|---|
| example | Clickstream | 58 min | Deep dive too short | Prepare two deep dives in advance |

## Links

- System Design Framework
- Capacity and Cost Estimation
- Trade-offs and Decision Records
