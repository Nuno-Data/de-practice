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

## Links

- Replication and Durability
- Compression and Serialization
