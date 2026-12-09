# Event Hubs

## Summary

Event Hubs is a **partitioned log for event streaming**, usable with AMQP and the Kafka protocol. It replaces running a Kafka cluster for many workloads.

## Key Concepts

| Item | Meaning |
|---|---|
| Namespace | Container, capacity and network settings |
| Event hub | Like a Kafka topic |
| Partition | Ordered sequence of events |
| Consumer group | Independent reader position |
| Checkpoint | Saved position, often in Blob Storage |
| Capture | Automatic files in storage |
| Schema Registry | Shared schemas |

**Limits checked at Microsoft Learn**

| Limit | Standard | Premium | Dedicated |
|---|---|---|---|
| Retention | 7 days | 90 days | 90 days |
| Event size | 1 MB | 1 MB | 20 MB |
| Partitions per hub | 32 | 100 | 1,024 |
| Consumer groups | 20 | 100 | 1,000 |

- One throughput unit: 1 MB/s or 1,000 events/s in, 2 MB/s or 4,096 events/s out
- Event Grid notifies about events. Service Bus is for commands and queues

## Deep Dive

**A log and not a queue**

Events are appended to partitions and kept until retention ends. Reading does not remove. Every consumer group has its own position. A queue such as Service Bus gives a message to one worker, locks it, and removes it after completion, with dead letter, sessions and scheduling. If the question contains "each message must be handled once by one worker", think Service Bus. If it contains "many readers, replay, high volume", think Event Hubs.

**Capacity on Standard**

One throughput unit gives 1 MB or 1,000 events per second in, and 2 MB or 4,096 events out. The first limit reached counts. Small events hit the event count, so batch them: the client's batch is many events, and the event count still applies, while request overhead falls. Auto-inflate raises units up to a limit but does not lower them again by itself. Egress is shared by all consumer groups: three groups reading everything need three times the egress. At 1 MB/s in with three full readers you need 3 MB/s out and so two units.

**Premium and Dedicated**

Premium: processing units with isolation, longer retention, more partitions, dynamic partition addition. Dedicated: own cluster. Choose Premium when noisy neighbors, latency or private limits matter.

**Partitions**

They set the maximum parallel consumers of a group. On Standard the count cannot be increased later. On Premium it can, but keys then map differently, which breaks ordering for a key around the change. Choose for the peak in two years. Too many partitions make batches small and Capture files small.

**Keys and order**

The same key goes to the same partition, and order is kept inside it. Order is not kept across retries of several producers or after partition changes. A dominant key gives a hot partition limited to about 1 MB/s in on a throughput unit model. Without key, events spread evenly.

**Checkpoints**

The client saves position to Blob Storage. Process first, then checkpoint: at least once. Checkpoint every event is slow and costly. Every N events or seconds is normal, and the rest is read again after a crash. Store results with a unique event ID, or upsert. Kafka clients store offsets in Event Hubs itself.

**Kafka compatibility**

Change bootstrap server and authentication. Namespace is the cluster, event hub is the topic. Compaction and transactions have conditions by tier, and some admin APIs differ. Test with your client before saying "no change".

**Capture**

Writes Avro files by time or size to the lake, with no code and no consumer load on your side. Empty windows make empty files unless disabled. Great as raw archive and replay beyond retention. Parquet output is available by other routes.

**Geo**

Geo-disaster recovery copies metadata only: not events. Geo-replication (Premium, Dedicated) copies data as well. This difference is a favorite question.

**Monitoring**

Incoming and outgoing bytes, throttled requests, consumer lag per partition (compare last sequence number with checkpoint), time lag, Capture backlog. Alert on age of oldest unread event compared with retention.

**Egress decides the units**

```python
from math import ceil

mb_in, events_in, groups = 4, 3000, 3
need = [ceil(mb_in), ceil(events_in / 1000), ceil(mb_in * groups / 2)]
print(need, max(need))
```

**Output:** [4, 3, 6] 6. Reading by three groups needs more than writing.

**How long until data is lost**

```python
retention_hours, lag_hours, growth_per_hour = 168, 30, 0.5
print((retention_hours - lag_hours) / growth_per_hour)
```

**Output:** 276.0 hours until the oldest unread event expires, if lag grows at this rate

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Event log | Event Hubs | Kinesis, MSK | Pub/Sub, Managed Service for Apache Kafka |
| Queue | Service Bus | SQS | Pub/Sub |
| Notification | Event Grid | EventBridge, SNS | Eventarc |

## Examples

**Python: throughput units**

```python
from math import ceil

events, kb = 6000, 0.5
print(max(ceil(events / 1000), ceil(events * kb / 1024)))
```

**Output:** 6. The number of events is the limit here, not the bytes.

**Python: key to partition**

```python
import zlib

def partition(key, count=4):
    return zlib.crc32(key.encode()) % count

print([partition(k) for k in ("car-1", "car-2", "car-1", "car-3")])
```

**Output:** [1, 3, 1, 1]. The same key always gets the same partition. The real hash function is different.

**Python: checkpoint and duplicates**

```python
events = list(range(1, 8))
processed, checkpoint = [], 0
for e in events[:5]:
    processed.append(e)
    if e % 3 == 0:
        checkpoint = e
for e in [x for x in events if x > checkpoint]:
    processed.append(e)
print(len(processed), len(set(processed)))
```

**Output:** 9 7. Events 4 and 5 are processed twice after the crash.

**Kafka client settings**

```text
bootstrap.servers=evhns-data.servicebus.windows.net:9093
security.protocol=SASL_SSL
sasl.mechanism=OAUTHBEARER
topic=orders
```

## Common Pitfalls

- Assuming exactly once processing
- Too few partitions on Standard, where they cannot be added later
- One slow consumer group for two applications
- Retention shorter than a possible outage

## Interview Questions

**1. Event Hubs, Service Bus or Event Grid?**

Event Hubs for streams of data, Service Bus for messages that must be handled one by one, Event Grid for notification that something happened.

**2. How many partitions?**

At least the needed parallel readers with room for growth.

**3. Is it Kafka?**

It speaks the Kafka protocol, but is a managed service with other limits and operations.

## Interview Answers in Depth

**Consumers are behind and lag grows. What do you do?**

**Strong answer:** Look at lag by partition. If one is behind, a hot key or a poison event. If all, compare processing rate with arrival, add readers up to the number of partitions, batch the writes, check throttled egress. Protect retention: raise it or start Capture. Replay from the lake if needed.

**Trap:** adding more consumers than partitions.

**How do you get effectively exactly once?**

**Strong answer:** At least once delivery, with idempotent write by event ID, or commit of results and offsets in one transaction. Checkpoint after the write.

**What does geo-disaster recovery protect?**

**Strong answer:** The alias and configuration. The events remain in the failed region. For data use geo-replication or write to two namespaces.

**Follow-up: what happens to consumer positions?** They must be handled explicitly for the option chosen, so test failover.

## Links

- Kafka Architecture: Brokers, Topics, Partitions
- Kinesis and MSK
