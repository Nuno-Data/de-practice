# Pub/Sub

## Summary

Pub/Sub delivers messages from topics to subscriptions. Design for **redelivery, ordering needs, idempotency and replay**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Topic | Receives messages |
| Subscription | Independent delivery stream |
| Acknowledgment | Marks successful handling |
| Ordering key | Orders within a key when enabled |
| Dead-letter topic | Receives eligible failed messages |
| Retention and seek | Support replay |

- Exactly-once delivery applies to supported pull subscriptions and has latency trade-offs
- Publisher retries can still create separate messages
- Dead-letter forwarding is best effort and can affect ordering

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Event stream | Kinesis | Pub/Sub |
| Fan-out | SNS to SQS | Topic to subscriptions |
| Dead letter | SQS dead-letter queue | Pub/Sub dead-letter topic |

## Examples

**Python: independent subscriptions**

```python
topic = ["a", "b"]
acknowledged = {"analytics": {"a"}, "email": set()}
print({name: [message for message in topic if message not in acks] for name, acks in acknowledged.items()})
```

**Output:** {'analytics': ['b'], 'email': ['a', 'b']}

**Python: idempotent handler**

```python
seen, total = set(), 0
for event_id, amount in [("e1", 20), ("e1", 20), ("e2", 30)]:
    if event_id not in seen:
        seen.add(event_id)
        total += amount
print(total)
```

**Output:** 50. Use durable state in production.

**Python: dead-letter decision (simulation)**

```python
def route(attempts, maximum=5):
    return "dead-letter" if attempts >= maximum else "retry"

print(route(4), route(5))
```

**Output:** retry dead-letter

**Python client**

```text
import json
from google.cloud import pubsub_v1

publisher = pubsub_v1.PublisherClient()
topic = publisher.topic_path("project-id", "orders")
future = publisher.publish(topic, json.dumps({"event_id": "e1"}).encode(), event_type="order_created")
print(future.result())
```

## Common Pitfalls

- Assuming one message means one business effect
- Acknowledging before durable work
- Expecting global ordering

## Interview Questions

**1. Topic or subscription?**

A topic receives messages. Each subscription delivers independently.

**2. How do you process once?**

Use stable event IDs, durable deduplication and idempotent effects.

**3. What can exactly-once delivery not fix?**

Duplicate publishing or repeated external side effects.

## Links

- Delivery Semantics
- Late and Duplicate Data
