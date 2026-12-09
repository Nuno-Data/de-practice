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

## Deep Dive

**A queue and a log mixed**

A topic receives messages, every subscription gets its own copy, and within a subscription each message goes to one consumer and is acknowledged individually. Unlike Kafka there are no partitions or consumer offsets to manage. Scaling is automatic. Price: order is only by ordering key, and replay is by time or snapshot rather than by offset.

**At least once, in detail**

Message is delivered, ack deadline starts (10 seconds default, up to 600). If there is no ack, it is delivered again. The client library extends leases while your code works. If processing takes 12 minutes or the process freezes, a duplicate is processed elsewhere. So make handlers idempotent by a business ID and not by message ID: a publisher retry creates another message ID for the same event. That point distinguishes good answers.

**Exactly-once delivery**

Available on pull subscriptions in a region: an acknowledged message is not redelivered, with ack confirmation. It does not remove publisher duplicates and does not make an external effect atomic. You still need an idempotent sink.

**Ordering keys**

Messages with the same key and region are delivered in order, if enabled on the subscription. If one fails, the later ones with that key wait. Throughput per key is limited (about 1 MB/s). Choose the entity, such as order ID, and never a constant.

**Dead letter**

After N attempts (5 to 100) the message goes to another topic. Need: permissions for the service agent, a subscription on the dead-letter topic (or messages vanish), alert, and replay tool. The delivery count is approximate.

**Flow control**

Without limits a consumer pulls thousands of messages into memory, deadlines expire, everything is redelivered, and load multiplies. Set max outstanding messages and bytes to what you can process within the deadline.

**Retention and replay**

Subscriptions keep unacknowledged messages 7 days by default, up to 31 days for topic retention. Seek to a timestamp replays acknowledged messages if retained. Snapshot before a deployment, seek back if the code was wrong. Replay means duplicates in downstream, so idempotency again.

**Push, pull, export**

Pull for throughput and control. Push to HTTPS for serverless. BigQuery subscription writes directly to a table with no code, Cloud Storage subscription writes files. Use export subscriptions if no transformation is needed: cheaper than Dataflow.

**Schemas**

Avro or Protocol Buffers attached to a topic reject bad publishes, with revisions for evolution. The earliest point to stop a bad producer.

**Metrics**

oldest_unacked_message_age is the main one: age, not count. A count of 100,000 may be one minute of traffic. Age of 2 hours is a problem. Alert well before the retention.

**Global, with care**

Publishers write to the nearest region. Message storage policy restricts regions for residency. Cross-region delivery is charged.

**Message ID or business ID?**

```python
deliveries = [("m1", "order-7"), ("m1", "order-7"), ("m2", "order-7")]
by_message = {m for m, _ in deliveries}
by_business = {b for _, b in deliveries}
print(len(deliveries), len(by_message), len(by_business))
```

**Output:** 3 2 1. A publisher retry made m2, so only the business ID finds the single event.

**Flow control against the deadline**

```python
def max_outstanding(deadline_s, seconds_each, workers, margin=0.5):
    return int(deadline_s * margin / seconds_each * workers)

print(max_outstanding(60, 2, 10), 1000 * 2 / 10, "seconds for 1000 messages")
```

**Output:** 150 200.0 seconds for 1000 messages. Holding 1,000 messages would pass the 60-second deadline unless leases are extended.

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

## Interview Answers in Depth

**Pub/Sub or Kafka?**

**Strong answer:** Pub/Sub for managed scaling, fan-out and Google integration with individual acknowledgement. Kafka for long retention, offset-based replay, partition order, ecosystem and several clouds. I ask about order, replay, throughput, operations and lock-in.

**Trap:** saying Pub/Sub is Kafka managed by Google.

**Messages are processed twice. Why and what do you do?**

**Strong answer:** Deadline expired, process restarted before ack, publisher retry or replay. I check processing time against lease, set flow control, deduplicate by business ID in the sink and test with repeated delivery.

**Follow-up: would exactly-once delivery fix it?** It reduces redelivery, not publisher duplicates or external effects.

**How do you get events into BigQuery?**

**Strong answer:** A BigQuery subscription if there is no logic, with dead letter for bad schemas. Dataflow when I need windows, enrichment or deduplication. I monitor age and reconcile counts.

## Links

- Delivery Semantics
- Late and Duplicate Data
