# Auto Loader

## Summary

Auto Loader incrementally discovers and processes new cloud files. A **checkpoint and schema location** preserve progress and schema knowledge.

## Key Concepts

| Feature | Purpose |
|---|---|
| cloudFiles | Streaming source |
| Checkpoint | File progress and query state |
| Schema location | Inferred schema history |
| Rescued data | Keeps unexpected values |
| Directory listing | Finds files by listing |
| File notification | Uses cloud events |

- availableNow processes available data, then stops
- Use separate checkpoints for separate queries

## Deep Dive

**Why not list the folder yourself?**

With 5 million files, each listing takes minutes and costs requests. You also need to remember what was processed, handle new columns, and restart safely. Auto Loader is a streaming source that does discovery, memory (RocksDB in the checkpoint), schema evolution and exactly-once file processing together with the Delta sink.

**Two discovery modes**

Directory listing: simple, no extra permissions, good for moderate numbers, and benefits from incremental listing if names sort by time. File notification: the cloud's events go to a queue that Auto Loader reads. Scales to millions per hour, needs permissions and services. Newer managed file events with external locations reduce that setup. Notifications may be late or lost, so a periodic full listing backfill is a wise addition.

**Exactly once, precisely**

Each file path is processed once per checkpoint. If the same content arrives under another name, it is processed again. If a file is overwritten with the same name, it is ignored by default, or processed again with allowOverwrites, which may duplicate rows. Therefore business deduplication is still needed. Precise and often asked.

**Schema inference and evolution**

The schema is sampled and stored in the schema location. On a new column, the default mode addNewColumns stops the stream with an error and records the new schema. The restart continues. So automatic restart is required, as a job retry. Other modes: rescue (never stop, put in _rescued_data), failOnNewColumns, none. With JSON, types are strings unless inferColumnTypes. Give schemaHints for important columns such as amounts and dates.

**Rescued data**

Values which do not match type or schema are kept as JSON in _rescued_data. Monitor the count of rows with a non-null value. If it rises from 0 to 30 percent, the source changed. Without monitoring, rescued means hidden.

**Triggers**

availableNow processes everything present then stops: batch cost with streaming state. Run hourly by a job. Continuous running only when minutes matter. Limit with maxFilesPerTrigger and maxBytesPerTrigger so that first backfill does not overwhelm memory.

**Backfill**

A first run over 2 years uses a large cluster, and the next runs a small one. Use includeExistingFiles, limits per trigger, and separate compute for the first.

**Checkpoint rules**

One checkpoint for each stream and sink. Never shared, never deleted casually: deletion means that all files are processed again and, with append, duplicated. Changing the source path or certain options needs a new checkpoint. Keep it in governed storage with no lifecycle rule. A bucket rule that deleted checkpoint files after 30 days is a real incident.

**Metadata columns**

Add _metadata.file_path, file_modification_time and processing time. They make debugging possible: which file gave this row? And file-level reconciliation.

**Alternatives**

COPY INTO: SQL, idempotent per file, good for thousands of files. Streaming tables with read_files in SQL use Auto Loader internally. Plain spark.read for one-off loads.

**File names are the memory**

```python
processed, rows = set(), []

def load(path, content, allow_overwrites=False, version=1):
    key = (path, version) if allow_overwrites else path
    if key in processed:
        return 0
    processed.add(key)
    rows.extend(content)
    return len(content)

print(load("a.json", [1, 2]), load("a.json", [1, 2, 3]), load("a_copy.json", [1, 2]), len(rows), len(set(rows)))
```

**Output:** 2 0 2 4 2. An overwritten file is ignored, a copy is loaded again.

**Watch rescued data**

```sql
CREATE OR REPLACE TABLE bronze AS SELECT * FROM (VALUES
    (DATE '2026-01-01', NULL), (DATE '2026-01-01', NULL), (DATE '2026-01-02', '{"amnt": 5}'), (DATE '2026-01-02', NULL)
) AS t(day, rescued);
SELECT day, ROUND(AVG(CASE WHEN rescued IS NOT NULL THEN 1 ELSE 0 END), 2) AS rescued_share FROM bronze GROUP BY day ORDER BY day;
```

**Result:** 0.0 on the first day and 0.5 on the second, which needs an alert.

## AWS and GCP

| File source | AWS | GCP |
|---|---|---|
| Storage | S3 | Cloud Storage |
| Events | S3 and queue services | Cloud Storage and Pub/Sub |
| Native alternative | Glue, Lambda | Cloud Run, Dataflow |

## Examples

**Python: discover each file version once (simulation)**

```python
checkpoint = {("orders-1.json", "v1")}
available = [("orders-1.json", "v1"), ("orders-2.json", "v1"), ("orders-1.json", "v2")]
new = [item for item in available if item not in checkpoint]
print(new)
```

**Output:** orders-2 version 1 and orders-1 version 2. Replaced files need an explicit source policy.

**Python: rescue unexpected fields (simulation)**

```python
expected = {"id", "total"}
event = {"id": 1, "total": 20, "coupon": "NEW"}
known = {key: value for key, value in event.items() if key in expected}
rescued = {key: value for key, value in event.items() if key not in expected}
print(known, rescued)
```

**Output:** {'id': 1, 'total': 20} {'coupon': 'NEW'}

**Databricks Auto Loader**

```text
orders = (
    spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", "/Volumes/main/ops/checkpoints/orders/schema")
    .load("/Volumes/main/raw/orders/")
)

query = (
    orders.writeStream
    .option("checkpointLocation", "/Volumes/main/ops/checkpoints/orders")
    .trigger(availableNow=True)
    .toTable("main.bronze.orders")
)
```

## Common Pitfalls

- Reusing a checkpoint for another query
- Deleting checkpoints to fix an unexplained error
- Accepting all schema changes automatically

## Interview Questions

**1. Why use a checkpoint?**

To recover progress and state.

**2. What is rescued data?**

Values that did not fit the expected schema.

**3. Listing or notifications?**

Listing is simpler. Notifications can suit larger or lower-latency sources with event setup.

## Interview Answers in Depth

**How does Auto Loader guarantee that files are processed once?**

**Strong answer:** Discovered files are stored in the checkpoint's key-value state, and the micro-batch commits with the Delta transaction. It is once per path and checkpoint. Copies or overwrites are business duplicates that I handle in silver.

**Trap:** "exactly once, so no deduplication".

**What happens when a new column appears?**

**Strong answer:** By default the stream stops, records the new schema and continues after restart. I configure retries, alert, hints for critical types, and monitor rescued data. For strict contracts I use failOnNewColumns or quarantine.

**Follow-up: and a type change?** The value goes to rescued data, the column becomes null for that row, so null rates must be monitored.

**Directory listing or notifications?**

**Strong answer:** Listing for moderate volume and simplicity. Notifications or managed file events for large numbers or low latency, with periodic backfill to catch missed events.

## Links

- File and Object Storage Ingestion
- Structured Streaming
