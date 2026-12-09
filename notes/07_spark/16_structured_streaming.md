# Structured Streaming

## Summary

Structured Streaming treats a stream as a continuously growing table. It usually processes **micro-batches** and stores progress and state through checkpoints.

## Key Concepts

| Feature | Purpose |
|---|---|
| Source | Reads events |
| Sink | Writes results |
| Trigger | Controls processing |
| Checkpoint | Stores progress and state |
| Watermark | Estimates event-time progress for state cleanup |
| Output mode | Append, update or complete |

- End-to-end guarantees depend on source, query and sink
- A watermark does not guarantee that every later event is immediately dropped
- Use stable checkpoint locations and do not share one between queries

## Deep Dive

**A stream as a table that grows**

The central idea is that a stream is an unbounded table, and your query is a normal query over it. Spark runs it incrementally: each trigger takes the new rows, updates what is needed, and emits results. You write almost the same DataFrame code as for batch. What you must add are answers to questions that batch does not ask: how late can data be, how long is state kept, when is a result final, and what happens after a failure.

**The life of a micro-batch**

1. The engine asks the source which offsets are available
1. It writes the planned offset range to the checkpoint
1. It runs the query on that range as a Spark job
1. The sink writes the result
1. It records the commit in the checkpoint

If the application fails after the offsets are planned but before the commit, the same range is run again. So the source must be replayable and the sink idempotent or transactional. That is how end-to-end exactly-once is achieved: not magic, but replay plus idempotence.

**The checkpoint is the identity of the query**

It stores offsets, commits and state. Delete it, and the query forgets everything, and may reprocess or skip data. Share it between two queries, and both break. Change the query in an incompatible way, such as a different grouping key, and the old state no longer fits. Treat checkpoint locations like production data: named, backed by durable storage and never deleted as a first reaction.

**Triggers**

By default a new micro-batch starts as soon as the previous one ends. A processing-time trigger runs at intervals. availableNow processes everything available in several batches and stops, which is a wonderful tool: you write streaming code with exactly-once bookkeeping and run it as a scheduled batch job. It replaces many hand-made watermark tables.

**Event time, lateness and watermarks**

Aggregating by event time needs state for each window. Without a limit, state grows forever. A watermark says: when I have seen events up to time T, I consider everything before T minus the delay to be complete. State for older windows can be dropped, and in append mode the result is emitted. The delay is a business decision: a larger one accepts more late data, uses more state and, in append mode, delays results.

A frequent misunderstanding: a watermark guarantees that data within the delay is not dropped. It does not guarantee that data later than the delay is dropped immediately. It may still be included if the window is still open.

The watermark is computed from the previous batch, and with several inputs the slowest one usually determines progress. An idle source can hold everything back.

**Output modes**

| Mode | Emits | Needs |
|---|---|---|
| Append | Only final rows | A watermark for aggregations |
| Update | Changed rows | A sink that can update |
| Complete | The entire result | Small result, all state kept |

Choosing append for an aggregation and seeing nothing for ten minutes is correct behavior: the window is not final yet.

**State is the hard part**

Windows, deduplication, stream joins and custom logic keep state in a store on the executors, with versions saved to the checkpoint. State size drives memory, batch time and recovery. Measure the number of state rows and its memory. A state store based on RocksDB keeps state outside the JVM heap and suits large state. Deduplication without a watermark stores every key forever. Stream-stream joins need time bounds on both sides for the same reason.

**foreachBatch**

It gives you each micro-batch as a DataFrame with a batch ID, so you can MERGE into a table or write to several sinks. It may run twice for the same batch, so use the batch ID, or keys and MERGE, to be idempotent. If you write to two systems, one may succeed and the other fail, so each must be safe to repeat.

**Is it keeping up?**

Compare input rows per second with processed rows per second. If processing is slower for long, lag grows without limit. Batch duration greater than the trigger interval is the first sign. Limit the data per batch, so that a restart after an outage does not create a batch that is too large to finish. Then scale: partitions in Kafka, shuffle partitions, executors. Note that the number of shuffle partitions is fixed in the state at first start for stateful queries, so plan it.

**Upgrades and changes**

Stateless changes, such as another filter, are usually safe. Changing aggregation keys, schemas of state or the number of sources may not be. A safe method is to start a new query with a new checkpoint beside the old one, backfill, compare, and switch.

**When not to stream**

If consumers look at a dashboard once each morning, a scheduled job is cheaper, simpler and easier to repair. Streaming costs continuous compute and operational attention.

**A watermark in miniature**

```python
delay, max_seen, open_windows, final = 10, 0, {}, []
for t in [3, 12, 7, 24, 5, 40]:
    window = t // 10 * 10
    watermark = max_seen - delay
    if window + 10 > watermark:
        open_windows[window] = open_windows.get(window, 0) + 1
    max_seen = max(max_seen, t)
    for w in sorted(open_windows):
        if w + 10 <= max_seen - delay:
            final.append((w, open_windows.pop(w)))
print(final, open_windows)
```

**Output:** [(0, 2), (10, 1), (20, 1)] {40: 1}. Event 5 arrived after window 0 was finalized and was dropped.

## AWS and GCP

| Component | AWS | GCP |
|---|---|---|
| Event source | Kinesis, MSK | Pub/Sub through a suitable connector, Managed Service for Apache Kafka |
| Processing | EMR, Glue streaming | Managed Service for Apache Spark |
| Checkpoints | S3 | Cloud Storage |
| Managed alternative | Managed Service for Apache Flink | Dataflow |

## Examples

**Use the same aggregation on batch data**

```python
events = spark.createDataFrame(
    [("2026-01-01 10:01:00", "A"), ("2026-01-01 10:04:00", "A"), ("2026-01-01 10:07:00", "B")],
    ["event_time", "key"],
).withColumn("event_time", F.to_timestamp("event_time"))
result = events.groupBy(F.window("event_time", "5 minutes"), "key").count()
rows = result.select(F.date_format("window.start", "HH:mm").alias("start"), "key", "count").orderBy("start").collect()
print([tuple(row) for row in rows])
```

**Output:** [('10:00', 'A', 2), ('10:05', 'B', 1)]

**Build a streaming query without starting it**

```python
stream = spark.readStream.format("rate").option("rowsPerSecond", 5).load()
counts = (
    stream.withWatermark("timestamp", "10 minutes")
    .groupBy(F.window("timestamp", "5 minutes"))
    .count()
)
print(stream.isStreaming, counts.isStreaming)
```

**Output:** True True

**Kafka to Parquet**

```text
events = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "broker:9092")
    .option("subscribe", "orders")
    .load()
)
orders = events.select(F.from_json(F.col("value").cast("string"), "id INT, total DOUBLE").alias("data")).select("data.*")
query = (
    orders.writeStream.format("parquet")
    .option("path", "s3://my-bucket/orders/")
    .option("checkpointLocation", "s3://my-bucket/checkpoints/orders/")
    .trigger(availableNow=True)
    .start()
)
```

**Deduplicate with a watermark**

```text
unique = (
    events.withWatermark("event_time", "30 minutes")
    .dropDuplicatesWithinWatermark(["event_id"])
)
```

**Idempotent foreachBatch**

```text
def load(batch, batch_id):
    batch.createOrReplaceTempView("changes")
    batch.sparkSession.sql(
        "MERGE INTO orders t USING changes s ON t.id = s.id "
        "WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *"
    )

query = orders.writeStream.foreachBatch(load).option("checkpointLocation", "/checkpoints/orders").start()
```

This MERGE form needs a supporting table format, and source keys must be unique per batch.

## Common Pitfalls

- Deleting or reusing checkpoints
- Keeping unlimited state
- Assuming exactly-once for every external action
- Changing a stateful query without checking compatibility

## Interview Questions

**1. What is a watermark?**

A moving event-time threshold used to handle late data and clean state.

**2. What does a checkpoint store?**

Progress and query state needed for recovery.

**3. How do you make foreachBatch safe?**

Use idempotent writes and batch or event identifiers.

## Interview Answers in Depth

**How does Structured Streaming achieve exactly-once?**

**Strong answer:** It records planned offsets and commits in a checkpoint, uses a replayable source, and needs an idempotent or transactional sink. After a failure the same offsets are processed again and the sink ignores or overwrites the duplicate batch. External side effects are not covered unless I make them idempotent.

**Trap:** saying Spark guarantees it for every sink.

**What is a watermark?**

**Strong answer:** A moving threshold, the maximum event time seen minus an allowed delay. It lets Spark finalize windows and drop old state. Data within the delay is kept. Later data may be dropped. I choose the delay from measured lateness and business needs, and I track what is dropped.

**A streaming job falls behind. What do you do?**

**Strong answer:** I check input against processing rate, batch duration, state size, skew and sink time. I look for a slow external write first, then skew and shuffle partitions, then add capacity and source partitions. I cap rows per trigger to keep batches stable. If the delay is temporary, I estimate the catch-up time and check source retention.

**Can you change a streaming query without losing data?**

**Strong answer:** Compatible changes can restart from the same checkpoint. Incompatible stateful changes need a new checkpoint: I run the new query in parallel from a known offset, compare results, then switch consumers.

## Links

- Event Time, Processing Time and Watermarks
- Delivery Semantics
