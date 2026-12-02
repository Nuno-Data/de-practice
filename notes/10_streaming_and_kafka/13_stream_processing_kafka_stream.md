# Stream Processing: Kafka Streams, Flink, Spark

## Summary

Stream processors transform, join and aggregate events with state. Choose one from **latency, state, language, ecosystem and operations**.

## Key Concepts

| Tool | Strong fit |
|---|---|
| Kafka Streams | JVM application processing Kafka |
| Flink | Large stateful event-time processing |
| Spark Structured Streaming | Unified Spark batch and streaming |
| Beam | Portable pipeline model with runners |
| Simple consumer | Straightforward custom work |

- **Stateless** work handles each record independently
- **Stateful** work keeps information for joins, windows or deduplication
- Checkpoints or changelogs help recover state

## AWS and GCP

| Tool | AWS | GCP |
|---|---|---|
| Flink | Managed Service for Apache Flink | Run on GKE or a supported environment |
| Beam | Run with a supported runner | Dataflow |
| Spark | EMR, Glue | Managed Service for Apache Spark |
| Kafka Streams | ECS or EKS with MSK | GKE or Cloud Run worker design with Managed Kafka |

## Examples

**Python: stateless processing**

```python
events = [{"total": 20}, {"total": -1}, {"total": 30}]
print([event["total"] * 2 for event in events if event["total"] >= 0])
```

**Output:** [40, 60]

**Python: stateful aggregation with a checkpoint**

```python
import json

state, checkpoint = {"offset": 0, "totals": {}}, None
events = [("Porto", 20), ("Lisbon", 10), ("Porto", 30)]
for offset, (city, amount) in enumerate(events):
    state["totals"][city] = state["totals"].get(city, 0) + amount
    state["offset"] = offset + 1
    if offset == 1:
        checkpoint = json.dumps(state)
recovered = json.loads(checkpoint)
for city, amount in events[recovered["offset"]:]:
    recovered["totals"][city] = recovered["totals"].get(city, 0) + amount
print(recovered["totals"])
```

**Output:** {'Porto': 50, 'Lisbon': 10}

**Python: join a stream to reference data**

```python
customers = {7: "Ana"}
orders = [{"id": 1, "customer_id": 7}, {"id": 2, "customer_id": 99}]
print([{**order, "name": customers.get(order["customer_id"], "Unknown")} for order in orders])
```

**Output:** Ana for order 1, and Unknown for order 2

**Python: join two event streams within time**

```python
orders = [(1, 10), (2, 20)]
payments = [(1, 14), (2, 40)]
print([(order, time, paid) for order, time in orders for payment, paid in payments if order == payment and abs(time - paid) <= 10])
```

**Output:** [(1, 10, 14)]

**Flink SQL: continuous aggregation**

```text
SELECT city, COUNT(*) AS orders, SUM(total) AS revenue
FROM orders
GROUP BY city;
```

**Beam pipeline**

```text
import apache_beam as beam

with beam.Pipeline() as pipeline:
    (
        pipeline
        | beam.Create([("Porto", 20), ("Porto", 30), ("Lisbon", 10)])
        | beam.CombinePerKey(sum)
        | beam.Map(print)
    )
```

## Common Pitfalls

- Keeping state without expiration
- Joining streams without time bounds
- Choosing a processor before testing state and recovery
- Assuming a processing guarantee covers every sink

## Interview Questions

**1. Kafka Streams or Flink?**

Kafka Streams is a library for Kafka-centered JVM applications. Flink is a distributed engine with broad streaming features.

**2. What is stateful processing?**

Processing that keeps information between events.

**3. Why use checkpoints?**

To recover coordinated progress and state after failure.

## Links

- Structured Streaming
- Windowing: Tumbling, Sliding, Session
