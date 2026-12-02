# Consumers and Consumer Groups

## Summary

A consumer group divides topic partitions among members. Different groups can **read the same events independently**.

## Key Concepts

| Concept | Meaning |
|---|---|
| Consumer | Reads assigned partitions |
| Consumer group | Shares partitions for one application |
| Poll | Gets records and supports progress |
| Assignment | Maps partitions to members |
| Commit | Saves group progress |
| Lag | Distance from the latest available offset |

- In a classic consumer group, one partition has at most one active member
- Extra members can be idle when there are fewer partitions
- Kafka share groups offer a different, queue-like model and need compatible versions

## AWS and GCP

| Service | Scaling unit |
|---|---|
| AWS MSK | Kafka partitions and consumer groups |
| AWS Kinesis | Shards and consumers |
| GCP Managed Service for Apache Kafka | Kafka partitions and consumer groups |
| GCP Pub/Sub | Subscription subscribers |

## Examples

**Python: assign partitions**

```python
partitions, consumers = list(range(5)), ["c1", "c2", "c3"]
assignment = {name: [] for name in consumers}
for index, partition in enumerate(partitions):
    assignment[consumers[index % len(consumers)]].append(partition)
print(assignment)
```

**Output:** {'c1': [0, 3], 'c2': [1, 4], 'c3': [2]}

**Python: independent groups**

```python
log = ["a", "b", "c"]
offsets = {"analytics": 0, "fraud": 1}
print({group: log[offset:] for group, offset in offsets.items()})
```

**Output:** analytics reads three events, and fraud reads two.

**Python: calculate useful parallelism**

```python
partitions, consumers = 6, 10
print(min(partitions, consumers), max(0, consumers - partitions))
```

**Output:** 6 active and 4 idle consumers in a classic group

**Python: preserve order by key**

```python
from collections import defaultdict

events = [("A", 1), ("B", 1), ("A", 2)]
lanes = defaultdict(list)
for key, value in events:
    lanes[key].append(value)
print(dict(lanes))
```

**Output:** {'A': [1, 2], 'B': [1]}

**confluent-kafka consumer**

```text
from confluent_kafka import Consumer

consumer = Consumer({
    "bootstrap.servers": "broker:9092",
    "group.id": "orders-loader",
    "enable.auto.commit": False,
    "auto.offset.reset": "earliest",
})
consumer.subscribe(["orders"])
try:
    while True:
        message = consumer.poll(1.0)
        if message is None:
            continue
        if message.error():
            raise RuntimeError(str(message.error()))
        save_idempotently(message.value())
        consumer.commit(message=message, asynchronous=False)
finally:
    consumer.close()
```

Define save_idempotently for your target. Committing each message is clear but may limit throughput.

## Common Pitfalls

- Adding more consumers than useful partitions
- Committing records that are not processed
- Blocking too long between polls
- Breaking order with uncontrolled parallel work

## Interview Questions

**1. Can two groups read the same events?**

Yes. Each group keeps independent progress.

**2. How do you scale a classic group?**

Add members up to the useful partition count and improve processing.

**3. How do you preserve order?**

Keep one partition and key sequence in order through processing.

## Links

- Offsets and Rebalancing
- Concurrency: Threads, Processes, Async
