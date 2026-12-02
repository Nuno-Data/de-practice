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

## Links

- File and Object Storage Ingestion
- Structured Streaming
