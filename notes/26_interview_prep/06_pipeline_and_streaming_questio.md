# Pipeline and Streaming Questions

## Overview

These questions check whether you can build pipelines that are **correct when things go wrong**: reruns, late data, duplicates, schema changes, failures and backfills. For streaming, expect **delivery semantics**, **event time and watermarks**, **windows**, **Kafka partitions and consumer groups**, and **exactly-once**. The strongest answers always mention idempotency, monitoring and how to recover.

| Topic | What to be able to explain |
|---|---|
| Idempotency | Running the same load twice gives the same result: overwrite partitions or MERGE on keys |
| Incremental loads | Watermarks, CDC, lookback windows for late updates, handling deletes |
| Backfills | Partitioned reruns, limited concurrency, no impact on daily jobs |
| Data quality | Checks at ingestion and after transforms, blocking versus warning |
| Schema evolution | Additive changes, contracts, schema registry, compatibility modes |
| Delivery semantics | At most once, at least once, exactly once (effectively once) |
| Event time | When the event happened, not when it arrived; watermarks bound lateness |
| Windows | Tumbling, sliding (hopping), session |
| Kafka | Topics, partitions, ordering per partition, consumer groups, offsets, lag |
| Batch versus streaming | Choose by required freshness and cost, not fashion |

**How to answer**

- Describe the happy path in one sentence, then spend most time on failures
- Say how you would detect a problem (monitoring and alerts) and how you would recover

## Questions

1. What does idempotent mean for a pipeline, and how do you achieve it?
1. How do you load data incrementally, including late updates and deletes?
1. How do you backfill a year of data safely?
1. What is the difference between at-least-once and exactly-once?
1. What are event time, processing time and watermarks?
1. How does Kafka guarantee ordering, and how do consumer groups scale?
1. How would you deduplicate a stream?
1. A source added a new column and the pipeline broke. How do you prevent it?

## Answers

**1. Idempotency.**

**Strong answer:** A rerun must not create duplicates or partial results. Options: overwrite a whole partition (delete-insert or insert overwrite for the run's date), MERGE on a business key, write to a staging table and swap atomically, and use deterministic inputs (the run's logical date, not now()).

```sql
CREATE TABLE target (id INTEGER PRIMARY KEY, amount DOUBLE);
INSERT INTO target VALUES (1, 10.0), (2, 20.0);
INSERT OR REPLACE INTO target VALUES (2, 25.0), (3, 30.0);
INSERT OR REPLACE INTO target VALUES (2, 25.0), (3, 30.0);
SELECT count(*), sum(amount) FROM target;
```

**Result:** (3, 65.0). Running the same upsert twice leaves the same result: idempotent.

**2. Incremental loads.**

**Strong answer:** Use a high watermark (updated_at or an increasing id) and reread a lookback window to catch late updates; better, use CDC from the database log, which also captures deletes. Save the new watermark only after the load succeeds. Reconcile counts with the source periodically.

**3. Backfilling a year.**

**Strong answer:** Make the pipeline parameterized by date and idempotent per partition, then run day by day or month by month with limited concurrency, at lower priority than daily jobs, with cost limits and data checks per partition. Test on one day first and compare with existing results.

**4. Delivery semantics.**

**Strong answer:** At-most-once can lose data; at-least-once never loses data but can duplicate it; exactly-once means each event affects the result once. In practice it is achieved with at-least-once delivery plus idempotent or transactional writes, such as Kafka transactions, or a sink that deduplicates by key.

**5. Event time and watermarks.**

**Strong answer:** Event time is when it happened, processing time when we saw it. Aggregating by event time gives correct results despite delays. A watermark says "we expect no more events older than max event time minus X", so windows can be finalized and state cleaned up; later events are dropped or sent to a correction path.

**Python: tumbling windows by event time with a watermark**

```python
events = [("10:00:05", 1), ("10:00:40", 1), ("10:01:10", 1), ("10:00:50", 1), ("10:03:30", 1), ("10:00:20", 1)]
def sec(t):
    h, m, s = map(int, t.split(":"))
    return h * 3600 + m * 60 + s
windows, max_seen, late, delay = {}, 0, [], 90
for t, v in events:
    ts = sec(t)
    max_seen = max(max_seen, ts)
    w = ts // 60 * 60
    if w + 60 <= max_seen - delay:
        late.append(t)
        continue
    windows[w] = windows.get(w, 0) + v
print({f"{w // 3600}:{w % 3600 // 60:02d}": n for w, n in sorted(windows.items())}, late)
```

**Output:** {'10:00': 3, '10:01': 1, '10:03': 1} ['10:00:20']. The 10:00:50 event arrived late but within the 90-second watermark and was counted; 10:00:20 arrived after the watermark passed the window end and was dropped.

**6. Kafka ordering and scaling.**

**Strong answer:** Ordering is guaranteed only within a partition, so events that must stay in order use the same key. A consumer group shares partitions between consumers, one consumer per partition at a time, so the maximum parallelism equals the number of partitions.

**7. Deduplicating a stream.**

**Strong answer:** Give every event a unique ID, keep the IDs seen within a time window in state (bounded by a watermark), and drop repeats; or write with an idempotent upsert on the ID in the sink.

**8. Schema changes.**

**Strong answer:** Agree on a data contract with the source team, use a schema registry with compatibility rules for events, make ingestion tolerant of additive columns (schema evolution in the table format), alert on unexpected changes, and run contract tests in CI.

## Mistakes to Avoid

- Describing only the happy path
- Using now() instead of the logical run date, which breaks reruns
- Claiming exactly-once without explaining the sink
- Forgetting deletes in incremental loads
- Choosing streaming when hourly batch meets the need

## Practice Log

| Date | Question | What went well | Gap | Next step |
|---|---|---|---|---|
| example | Explain watermarks | Clear definition | No example of late data | Practice the window example aloud |

## Links

- Idempotency and Reprocessing
- Event Time, Processing Time and Watermarks
- Delivery Semantics
