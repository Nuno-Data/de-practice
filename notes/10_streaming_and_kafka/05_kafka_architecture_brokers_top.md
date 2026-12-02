# Kafka Architecture: Brokers, Topics, Partitions

## Summary

Kafka stores events in replicated, append-only **topic partitions** on brokers. Partitions provide parallelism and order within each partition.

## Key Concepts

| Component | Purpose |
|---|---|
| Broker | Stores and serves records |
| Topic | Named category of records |
| Partition | Ordered append-only log |
| Record | Key, value, timestamp and headers |
| Leader | Handles a partition's normal writes |
| Follower | Replicates the leader |
| Controller | Manages cluster metadata |

- **KRaft** uses Kafka controllers for metadata
- Kafka 4 runs in KRaft mode without ZooKeeper
- Kafka guarantees order within a partition, not across a topic

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed Kafka | MSK Provisioned or Serverless | Managed Service for Apache Kafka |
| Native alternative | Kinesis Data Streams | Pub/Sub |
| Cross-cluster replication | MSK Replicator | Choose supported replication tooling |

## Examples

**Python: partition by key**

```python
import zlib

partitions = [[] for _ in range(3)]
for key, value in [("A", 1), ("B", 2), ("A", 3)]:
    partitions[zlib.crc32(key.encode()) % 3].append((key, value))
a_values = [value for partition in partitions for key, value in partition if key == "A"]
print(a_values)
```

**Output:** [1, 3]. The demonstration hash differs from Kafka's default hash.

**Python: changing partition count can move keys**

```python
import zlib

moved = [key for key in map(str, range(100)) if zlib.crc32(key.encode()) % 3 != zlib.crc32(key.encode()) % 4]
print(len(moved) > 0)
```

**Output:** True. Adding partitions can affect key ordering across time.

**Python: estimate partition count**

```python
import math

target, producer, consumer = 120, 20, 10
print(max(math.ceil(target / producer), math.ceil(target / consumer)))
```

**Output:** 12 as a starting estimate, before growth, skew and broker limits

**Create and inspect a topic**

```text
kafka-topics.sh --bootstrap-server broker:9092 --create --topic orders --partitions 6 --replication-factor 3 --config min.insync.replicas=2
kafka-topics.sh --bootstrap-server broker:9092 --describe --topic orders
```

## Common Pitfalls

- Expecting total topic order
- Choosing a key that creates a hot partition
- Adding partitions without checking key ordering
- Creating unnecessary partitions

## Interview Questions

**1. What does Kafka order?**

Records within one partition.

**2. Why use partitions?**

For parallel storage and processing.

**3. What is KRaft?**

Kafka's built-in metadata quorum, which replaces ZooKeeper.

## Links

- Partitioning and Sharding
- Replication and Durability
