# Producers

## Summary

Producers serialize, partition, batch and send events. Reliable settings must match broker replication and the cost of **loss, duplication and delay**.

## Key Concepts

| Setting | Effect |
|---|---|
| acks | Required acknowledgment |
| enable.idempotence | Prevents supported producer retry duplicates |
| compression.type | Reduces transfer and storage |
| linger.ms | Waits to form batches |
| batch.size | Batch memory limit |
| delivery.timeout.ms | Overall delivery limit |
| transactional.id | Coordinates transactions |

- A key keeps related events in one partition while partitioning is unchanged
- Handle delivery callbacks and flush before shutdown

## Deep Dive

**The journey of one record**

send() serializes the key and value, chooses a partition, and puts the record in a buffer by partition. A background thread groups batches and sends them to leaders. The broker writes and replicates, then answers. The client calls your callback with success or an error. So send() returning means only that it is in memory. If the process ends now, the record is lost. flush and close before exit.

**acks**

0: do not wait, loss is possible at any failure. 1: the leader has written, and if it dies before replicating the record is lost. all: all in-sync replicas have it. With acks=all the meaning depends on min.insync.replicas: if only one replica is in sync and the minimum is 1, all means one. The usual safe combination is replication 3, minimum 2, acks all.

**Idempotence**

Enabled by default in modern clients. Each batch has a producer ID and sequence number, and the broker rejects repeated ones. It also keeps order with up to five requests in flight. It does not detect that your application sent the same order twice after a restart.

**Batching: the main lever**

batch.size limits a batch, linger.ms waits for more. With small waiting, batches are small and compression is poor. Waiting 10 to 50 ms often multiplies throughput and lowers broker load, for a delay that few analytics users would notice. Defaults changed in recent versions, so check instead of assuming.

**Compression**

It works per batch, so larger batches compress better. zstd or lz4 are frequent choices. The broker stores what the producer sent, if its own setting is producer. Compression reduces network, disk and replication cost at once.

**Buffer full**

If brokers are slow, the buffer fills, and send() blocks up to a limit and then throws. That is backpressure: your application must slow down, store locally, or drop by policy. An application that ignores errors in the callback loses data without any sign.

**Errors: which can be retried**

Leader not available, timeouts and not enough replicas can be retried, and the client does it until delivery.timeout.ms. Record too large, serialization and authorization errors cannot. Handle the final error: log with the key, count, store elsewhere, alert.

**Transactions**

A transactional.id identifies a logical producer. Begin, send to several partitions, add consumer offsets, commit. A new instance with the same ID fences the old one, so a zombie cannot write. The cost is extra latency, and consumers with read_committed wait for the end of open transactions: a hanging one holds them back.

**Partitioner**

With a key: hash. Without: records are collected in one partition for a batch and then another, which gives larger batches. A custom partitioner is a commitment that all producers in all languages must share. Different client libraries may hash differently, so the same key from Java and Python can go to different partitions. Configure the compatible one.

**The dual-write problem**

Saving to the database and sending to Kafka cannot be atomic. If the process dies between, they disagree. Use an outbox table with CDC. It is the most important pattern around producers.

**Timestamps and headers**

The record time is set by the producer or by the broker on arrival. For event time, put the real time in the value as well. Use headers for tracing and version, not for business facts.

**Batching in numbers**

```python
def requests_per_second(rate, record_kb, batch_kb, linger_ms):
    fill = batch_kb / record_kb
    arrive = rate * linger_ms / 1000
    return round(rate / max(1, min(fill, arrive)))

print([requests_per_second(5000, 1, 64, ms) for ms in (0, 5, 20)])
```

**Output:** [5000, 200, 78] requests per second in this simple model: waiting a little removes most of them.

**A callback that is not ignored**

```python
class Producer:
    def __init__(self, fail):
        self.fail, self.sent = fail, []
    def send(self, key, callback):
        if key in self.fail:
            callback(key, RuntimeError("too large"))
        else:
            self.sent.append(key)
            callback(key, None)

failed = []
producer = Producer({"b"})
for key in "abc":
    producer.send(key, lambda k, e: failed.append((k, str(e))) if e else None)
print(producer.sent, failed, len(producer.sent) + len(failed) == 3)
```

**Output:** ['a', 'c'] [('b', 'too large')] True

## AWS and GCP

| Service | Producer access |
|---|---|
| AWS MSK | Kafka client with supported IAM, TLS or SASL |
| AWS Kinesis | AWS SDK or Kinesis Producer Library |
| GCP Managed Service for Apache Kafka | Kafka client with supported Google authentication |
| GCP Pub/Sub | Google Cloud client |

## Examples

**Python: create a useful event**

```python
import json
from datetime import datetime, timezone
from uuid import uuid4

event = {
    "event_id": str(uuid4()),
    "event_type": "order_created",
    "event_time": datetime.now(timezone.utc).isoformat(),
    "version": 1,
    "data": {"order_id": 10, "total": 50},
}
print(json.loads(json.dumps(event))["data"]["order_id"])
```

**Output:** 10

**Python: form batches**

```python
from itertools import batched

messages = [f"m{number}" for number in range(7)]
print([len(batch) for batch in batched(messages, 3)])
```

**Output:** [3, 3, 1]

**Python: compare compressed batches**

```python
import gzip, json

messages = [json.dumps({"city": "Porto", "status": "paid"}).encode() for _ in range(100)]
separate = sum(len(gzip.compress(message)) for message in messages)
together = len(gzip.compress(b"\n".join(messages)))
print(together < separate)
```

**Output:** True

**Python: reject stale retry sequences (simplified)**

```python
accepted, last = [], -1
for sequence, value in [(0, "a"), (1, "b"), (1, "b"), (2, "c")]:
    if sequence == last + 1:
        accepted.append(value)
        last = sequence
print(accepted)
```

**Output:** ['a', 'b', 'c']

**confluent-kafka producer**

```text
import json
from confluent_kafka import Producer

producer = Producer({"bootstrap.servers": "broker:9092", "acks": "all", "enable.idempotence": True, "compression.type": "zstd"})

def delivered(error, message):
    if error is not None:
        raise RuntimeError(str(error))

producer.produce("orders", key="customer-7", value=json.dumps({"order_id": 10}), on_delivery=delivered)
producer.poll(0)
if producer.flush(30) > 0:
    raise TimeoutError("messages were not delivered")
```

## Common Pitfalls

- Ignoring delivery errors
- Choosing a key only for even distribution
- Assuming idempotent production removes application duplicates
- Creating a producer for every event

## Interview Questions

**1. What does acks=all mean?**

The leader waits for the required in-sync replicas.

**2. Why use a key?**

For partition selection and per-key order.

**3. What does producer idempotence protect?**

Supported duplicate writes caused by producer retries, within its guarantees.

## Interview Answers in Depth

**How do you configure a producer so that no data is lost?**

**Strong answer:** acks=all, replication 3, min.insync.replicas 2, idempotence on, a delivery timeout that fits the deadline, handling of final errors, flush before exit, and unclean election disabled. And for the source, an outbox, since no producer setting solves the dual write.

**Trap:** acks=all without min.insync.replicas.

**How do you increase throughput?**

**Strong answer:** Larger batches and a small linger, compression, more partitions if the limit is there, fewer tiny records, asynchronous sends, enough buffer, and looking at broker and network limits. I measure latency at the same time.

**What does the idempotent producer protect against?**

**Strong answer:** Duplicates and reordering from the client's own retries within a producer session. Not against the application sending the same event again, or across restarts without transactions.

**Follow-up: what does?** A business ID and deduplication by consumers.

## Links

- Replication and Durability
- Compression and Serialization
