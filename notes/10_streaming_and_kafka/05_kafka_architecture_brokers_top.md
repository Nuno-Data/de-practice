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

## Deep Dive

**Why Kafka is fast**

It does simple things in bulk. Writes are appended sequentially. The operating system's page cache serves recent reads from memory. Batches are stored and sent in the form in which they arrived, so the broker does not need to open each record. Consumers pull at their own speed. There is no index per message and no per-consumer delete. Being able to explain this is better than quoting throughput numbers.

**Topic and partition**

A topic is a name. The real unit is the partition: an ordered log on disk, divided into segments, with one leader replica. Parallelism, order and placement are all per partition.

**What a key really does**

The key is hashed to choose a partition. All records with the same key are in order in the same one, as long as the number of partitions stays the same. Add partitions and the key may go elsewhere: new records for customer 7 in partition 9 while old ones remain in 3, and order between them is lost. So choose a generous number at the beginning for keyed topics, or create a new topic and migrate.

**How many partitions?**

Take the larger of the needs of producers and consumers. If you need 100 MB/s and one consumer handles 10 MB/s, you need at least 10, perhaps 20 or 30 for growth. More partitions allow more parallelism, with more files, memory, recovery time and smaller batches. Thousands for a small topic is waste. A number with many divisors, such as 12 or 24, makes even distribution easier.

**Order, precisely**

Order holds within a partition, for records as they were written. A producer without idempotence that retries with several requests in flight may reorder. A consumer that processes in parallel threads reorders itself. If you need order by customer, the key must be customer, and processing must be sequential per key.

**Hot partitions**

One key with 30 percent of traffic fills one partition, whose consumer cannot keep up while others are idle. Options: a finer key if order by the coarse one is not needed, a suffix for distribution, separate treatment of the large customer. More partitions do not help, since one key goes to one.

**The controller and KRaft**

The controllers keep metadata: topics, leaders and replicas, as a replicated log with a majority protocol. Kafka 4 uses only this. ZooKeeper is history, but old clusters and questions still mention it. Three or five controllers, on separate machines in production.

**What happens when a broker fails**

The controller sees it, chooses new leaders from in-sync replicas, and clients refresh their metadata and retry. Typically seconds. Partitions with only one replica are unavailable. Data stays on the failed machine and catches up when it returns.

**Reading from followers**

Consumers can read from a replica in their own zone to reduce network cost. The data is slightly behind. In clouds, traffic between zones is often the largest part of the Kafka bill.

**Storage model**

Segments are closed by size or time, and retention deletes whole closed segments. Tiered storage moves old ones to object storage, so long retention does not need local disks, and adding brokers moves less data. Support varies with version and provider.

**Kafka or alternatives**

| Need | Candidates |
|---|---|
| Ecosystem, replay, many consumers | Kafka, managed Kafka |
| AWS native stream | Kinesis Data Streams |
| GCP native messaging | Pub/Sub |
| Simple work queue | SQS, Cloud Tasks |
| Kafka protocol, other engine | Redpanda and others |

Kinesis uses shards with fixed capacity or on-demand mode. Pub/Sub has no partitions to plan, and offers ordering by key if enabled.

**Adding partitions moves keys**

```python
from zlib import crc32

keys = [f"customer{i}" for i in range(1000)]
moved = sum(crc32(k.encode()) % 12 != crc32(k.encode()) % 16 for k in keys) / len(keys)
print(0.65 < moved < 0.85)
```

**Output:** True. About three quarters of the keys change partition when going from 12 to 16.

**How many partitions?**

```python
import math

def partitions(target_mb, producer_mb, consumer_mb, growth=2):
    return math.ceil(max(target_mb / producer_mb, target_mb / consumer_mb) * growth)

print(partitions(100, 50, 10))
```

**Output:** 20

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

## Interview Answers in Depth

**Why is Kafka fast?**

**Strong answer:** Sequential appends, page cache, batching and compression end to end, zero-copy transfer where possible, pull consumers and partition parallelism. It avoids per-message bookkeeping. With encryption some optimizations, such as zero copy, are reduced.

**How do you choose the key and the number of partitions?**

**Strong answer:** The key is the entity whose order matters, checked for skew. The number comes from throughput per partition, the slowest consumer, and growth. I avoid changing it later for keyed topics, because the mapping changes.

**Follow-up: one customer produces 40 percent. What then?** Treat it separately or use a finer key, accepting a smaller ordering scope.

**Trap:** saying that Kafka keeps order in a topic.

**What happens when a broker dies?**

**Strong answer:** For its leader partitions the controller elects new leaders from in-sync replicas. Clients retry after refreshing metadata. With replication 3, min in-sync 2 and acks all, writes continue with one broker lost and no acknowledged record is lost.

## Links

- Partitioning and Sharding
- Replication and Durability
