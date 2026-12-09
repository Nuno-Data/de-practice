# Project 4: Kafka Streaming Pipeline

## Goal

Build a **real-time pipeline**: a producer sends events (orders, clicks or a public stream such as Wikipedia recent changes) to Kafka, a stream processor computes **windowed aggregates by event time** with a watermark, duplicates are removed, and results land in a store a dashboard can query. The project shows streaming concepts that interviewers ask about: partitions and keys, consumer groups, offsets, delivery semantics, late data and lag monitoring.

**Requirements**

- Revenue per minute per country, visible within 30 seconds
- No double counting after a consumer restart
- Events up to 2 minutes late are still counted; later ones are logged

## Architecture

| Component | Role | Key decisions |
|---|---|---|
| Producer | Sends JSON or Avro events | Key by order ID or customer ID, acks=all, idempotent producer |
| Kafka topic | Durable ordered log | Partitions for parallelism, replication factor 3 in production |
| Schema registry | Event contracts | Backward compatible changes only |
| Stream processor | Windows, watermark, deduplication | Spark Structured Streaming, Flink or Kafka Streams |
| Sink | Results for queries | Upsert by window and country so replays do not double count |
| Monitoring | Health | Consumer lag, throughput, error topic size |

## Tech Stack

| Part | Local | AWS | GCP |
|---|---|---|---|
| Broker | Kafka in Docker (KRaft mode) | MSK or Kinesis Data Streams | Managed Kafka or Pub/Sub |
| Processing | Spark Structured Streaming or Flink | Managed Service for Apache Flink, EMR | Dataflow |
| Sink | Postgres or DuckDB | DynamoDB, Redshift, OpenSearch | Bigtable, BigQuery |
| Schema | Schema registry container | Glue Schema Registry | Schema registry in Managed Kafka |

## Steps

1. Run Kafka locally with Docker Compose and create a topic with several partitions.
1. Write a producer that sends events with keys and event timestamps, including duplicates and late events.
1. Write the stream processor: parse, deduplicate by event ID, window by event time with a watermark.
1. Write results with upserts and check that a restart does not double count.
1. Add monitoring for consumer lag and a dead-letter topic for invalid events.
1. Measure end-to-end latency and throughput, and record the numbers.

**Docker Compose: one Kafka broker in KRaft mode (local only)**

```text
services:
  kafka:
    image: apache/kafka:4.1.0
    ports:
      - "9092:9092"
    environment:
      KAFKA_NODE_ID: 1
      KAFKA_PROCESS_ROLES: broker,controller
      KAFKA_LISTENERS: PLAINTEXT://:9092,CONTROLLER://:9093
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
      KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT
      KAFKA_CONTROLLER_QUORUM_VOTERS: 1@localhost:9093
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
```

**Note:** checked as valid YAML only. Docker and Kafka are not installed here, so it was not started; check the current image tag before use.

**Python: what the stream processor must do (simulation)**

```python
import zlib

events = [("o1", "PT", 60, 10.0), ("o2", "DE", 75, 5.0), ("o1", "PT", 60, 10.0), ("o3", "PT", 130, 7.0), ("o4", "DE", 110, 3.0), ("o5", "PT", 300, 4.0), ("o6", "DE", 40, 9.0)]
partitions = 3
by_partition = {}
for oid, *_ in events:
    by_partition.setdefault(zlib.crc32(oid.encode()) % partitions, []).append(oid)
seen, windows, late, max_ts, delay = set(), {}, [], 0, 120
for oid, country, ts, amount in events:
    if oid in seen:
        continue
    seen.add(oid)
    max_ts = max(max_ts, ts)
    start = ts // 60 * 60
    if start + 60 <= max_ts - delay:
        late.append(oid)
        continue
    windows[(start, country)] = windows.get((start, country), 0) + amount
print(sorted(windows.items()), late, len(by_partition))
```

**Output:** [((60, 'DE'), 8.0), ((60, 'PT'), 10.0), ((120, 'PT'), 7.0), ((300, 'PT'), 4.0)] ['o6'] 2. The duplicate o1 is counted once; o4 arrives late but inside the 2-minute watermark and is added to its window; o6 arrives after the watermark passed its window and is set aside. With only six keys, the stable hash happens to use 2 of the 3 partitions; each order always maps to the same partition, so its events stay in order.

## Challenges and Lessons

- Ordering exists only within a partition: choose the key carefully
- Exactly-once needs an idempotent or transactional sink, not only Kafka settings
- Watermarks trade completeness for latency and state size
- Consumer lag is the main health signal; alert on it
- Test restarts and rebalances on purpose, not only the happy path

## Links

- Kafka Architecture: Brokers, Topics, Partitions
- Windowing: Tumbling, Sliding, Session
- Event Time, Processing Time and Watermarks
