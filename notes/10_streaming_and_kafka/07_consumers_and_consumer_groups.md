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

## Deep Dive

**Two models in one mechanism**

Members with the same group ID share the partitions, so each record goes to one of them: a queue. Different group IDs each receive everything: publish and subscribe. So scaling a service means same group, and adding a new use means new group. Accidentally using the same group ID in two applications gives each one half of the data, with no error. It is a classic incident, as is a test environment that steals partitions from production.

**The poll loop**

poll returns a batch. You process, commit and poll again. Two timers watch you. The heartbeat, in a background thread, proves that the process lives. max.poll.interval.ms proves that your processing progresses. If one batch takes 10 minutes and the limit is 5, the group believes you are stuck, gives your partitions to another, which receives the same batch and also takes 10 minutes. The result is an endless rebalance with nothing done. Reduce max.poll.records, speed up, or move the work to another thread with pause and resume.

**Parallelism limit**

With 12 partitions, 12 consumers are useful and the thirteenth waits. If processing one record takes 100 ms, a single consumer handles 10 per second, 12 handle 120. For 1,000 per second you need 100 partitions, or parallel processing within a consumer. Per-key parallelism inside keeps order per key, with more complex commits.

**Committing**

Commit the next offset to read, so last processed plus one. With parallel processing commit only up to the first unfinished record. Synchronous commits are safe and slower. Asynchronous ones may complete in another order. A common approach: asynchronous during work, synchronous at close.

**Where to start**

auto.offset.reset applies only when there is no valid committed position. earliest reads everything retained, latest begins with new records. With latest, a new group that starts after records arrived does not see them. And if a group is inactive longer than offset retention, its position is deleted, and it begins again by this rule: a service that returns after a long holiday may skip or repeat everything.

**Poison records**

One record that always fails blocks its partition for ever. Policy: retry a few times for temporary errors, then send it to a dead-letter topic with the reason, position and original bytes, and continue. If order by key matters, later records of the same key may need to wait as well. Alert on the number of dead letters. A dead-letter topic that nobody reads is a trash can.

**Retry without blocking**

Use retry topics with delays, 1 minute, 10 minutes, 1 hour. This gives up order. Say it.

**Slow dependency**

If the database is slow, retrying faster makes it worse. Pause partitions, continue polling, and resume later. A circuit breaker stops calls for a time.

**Fetching tuning**

fetch.min.bytes and wait time trade latency for efficiency. max.partition.fetch.bytes and the number of partitions determine memory: 100 partitions at 1 MB can be 100 MB for each fetch.

**Graceful shutdown**

Handle the stop signal: wake up the poll, finish or abandon the batch, commit, close. Without it, the group waits for the session timeout before others take over.

**Share groups**

Newer Kafka versions offer groups where several consumers share a partition, with per-record confirmation and delivery counts. It suits job distribution without order. Check version and client support.

**The timeout loop**

```python
def outcome(records, ms_each, max_poll_ms):
    return "progress" if records * ms_each <= max_poll_ms else "rebalance, batch repeated"

print(outcome(500, 1000, 300_000), "|", outcome(200, 1000, 300_000))
```

**Output:** rebalance, batch repeated | progress. With 500 records of one second and a limit of 5 minutes, it never advances.

**Commit only a continuous range**

```python
def next_commit(position, done):
    while position in done:
        position += 1
    return position

print(next_commit(10, {10, 11, 13, 14}), next_commit(10, {11, 12}))
```

**Output:** 12 10. Offset 12 is not finished, so 13 and 14 cannot be committed yet.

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

## Interview Answers in Depth

**What happens if you have more consumers than partitions?**

**Strong answer:** In a classic group the extra ones are idle and serve as standby. To scale I add partitions, with care for keys, or parallelize inside the consumer, or use share groups if order is not needed.

**Your consumer group rebalances continuously. Why?**

**Strong answer:** Processing exceeds max.poll.interval, heartbeats fail through pauses or network, members crash and restart, or deployments roll. I measure batch time, reduce records per poll, use static membership and cooperative assignment, fix crashes and improve shutdown.

**Trap:** only raising the timeout.

**How do you handle a record that cannot be processed?**

**Strong answer:** I distinguish temporary and permanent errors. Temporary: limited retry with backoff, pausing if the dependency is down. Permanent: dead-letter topic with context, continue, alert and provide a replay tool. I consider the order per key.

**Follow-up: the dead-letter write fails. What then?** Do not commit. Stop, as continuing would lose it.

## Links

- Offsets and Rebalancing
- Concurrency: Threads, Processes, Async
