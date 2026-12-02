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

## Links

- Event Time, Processing Time and Watermarks
- Delivery Semantics
