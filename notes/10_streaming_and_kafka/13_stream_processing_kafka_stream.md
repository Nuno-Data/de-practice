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

## Deep Dive

**What a processor adds to a consumer**

A plain consumer handles records one by one. A processor adds state that survives failures, event time with watermarks, windows, joins, parallel scaling and consistent recovery. If you need none of these, do not use one.

**Kafka Streams**

A library inside your Java application: no cluster. Each instance processes some partitions, keeps state in RocksDB locally, and writes a changelog topic to rebuild it. Deployment is that of a normal service. Input and output are Kafka. Parallelism is limited by partitions. State restoration after losing a disk can take a long time.

**Flink**

A cluster system designed for state and event time. Checkpoints record a consistent snapshot of all state and positions with barriers that flow through the job. After failure everything returns to the last checkpoint. Savepoints are planned snapshots to upgrade code. It supports very large state, low latency, complex event patterns, and SQL. The price is operation and learning.

**Spark Structured Streaming**

A query over an unbounded table, executed as small batches by default. Each batch has a range of offsets, a state version and a commit in the checkpoint. The same API as batch, and simple for teams that know Spark. Latency is commonly seconds. Lower-latency modes exist with restrictions, depending on version.

**How they recover**

| Engine | Progress | State |
|---|---|---|
| Kafka Streams | Committed offsets | Changelog topics, local store |
| Flink | Checkpoint | Snapshot in durable storage |
| Spark | Offset log, commit log | Versioned state store |

In all three, replay from the last consistent point plus idempotent or transactional output gives an exactly-once effect.

**Stateful joins**

Stream with stream: both sides are kept for a time window, so state is proportional to rate and window. Stream with table: look up the current value, or the value at the event's time, called a temporal join. Enriching with the current value makes replays different, since a customer's city today is not the one last month.

**Repartitioning is a shuffle**

Grouping by another key sends records through the network or an internal topic. It is the main cost. Skewed keys create a slow task, as in batch. Two-stage aggregation with a salt helps.

**Deduplication**

State of seen IDs with a time limit. In Spark, dropDuplicatesWithinWatermark. In Flink, keyed state with a time to live. Memory is rate x time.

**Upgrading a stateful job**

Changing a filter is easy. Changing the key, the window or the state type may make old state unreadable. In Flink give operators stable IDs and use savepoints. In Spark a checkpoint belongs to a query, and many changes require a new one. Then rebuild state by replay into a new output and switch. Plan it before you need it.

**Backpressure**

If a sink is slow, processing slows, reading slows, and lag grows. Look for the first operator that is busy all the time: that is the bottleneck. Others wait for it.

**State size, calculated**

A join of 2,000 events per second per side for 30 minutes with 500 bytes: 2 x 2,000 x 1,800 x 500 = 3.6 GB, plus overhead. For 24 hours 173 GB. The window is thus a cost decision.

**SQL engines for streams**

Flink SQL, ksqlDB and materialized views in streaming databases express the same with SQL. The questions of state, lateness and upgrade remain.

**Choosing**

Kafka in and out with a Java team: Kafka Streams. Large state, strict event time, low latency: Flink. Spark platform and seconds are fine: Structured Streaming. One simple transformation: a consumer or a function. On GCP, Dataflow with Beam. On AWS, Managed Service for Apache Flink.

**State of a stream join**

```python
def join_state_gb(rate, seconds, size):
    return round(2 * rate * seconds * size / 1e9, 1)

print(join_state_gb(2000, 1800, 500), join_state_gb(2000, 86_400, 500))
```

**Output:** 3.6 172.8

**Replaying with current reference data changes the past**

```python
history = [(0, "Porto"), (100, "Lisbon")]

def city_at(t):
    return [c for since, c in history if since <= t][-1]

events = [50, 150]
print([city_at(t) for t in events], [history[-1][1] for _ in events])
```

**Output:** ['Porto', 'Lisbon'] ['Lisbon', 'Lisbon']. The temporal join is reproducible, the current lookup is not.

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

## Interview Answers in Depth

**Flink or Spark Structured Streaming?**

**Strong answer:** Flink for low latency, large keyed state, complex event time and streaming-first teams. Spark if seconds of latency are fine, the team and platform use Spark, and batch and stream share code. I also consider operations, connectors and state upgrade.

**Trap:** Flink is real and Spark is fake streaming.

**How does a Flink checkpoint work?**

**Strong answer:** The coordinator injects barriers into the sources. Operators align barriers, snapshot their state and forward them. When all confirm, the checkpoint with source positions is complete. On failure, state and positions return to it. Sinks must be transactional or idempotent for an exactly-once effect end to end.

**State grows without end. What do you do?**

**Strong answer:** I look for missing watermarks or time to live, unbounded keys, long windows and late data. I limit them by business need, use approximate structures or pre-aggregation, and monitor state per operator. I test restoring time too.

**Follow-up: how do you change the state schema?** Compatible serializers, savepoint and test, or rebuild through replay.

## Links

- Structured Streaming
- Windowing: Tumbling, Sliding, Session
