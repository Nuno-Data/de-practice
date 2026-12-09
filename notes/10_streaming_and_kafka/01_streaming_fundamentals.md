# Streaming Fundamentals

## Summary

Streaming processes **unbounded events as they arrive**. It is useful when the value of acting soon justifies an always-on system.

## Key Concepts

| Term | Meaning |
|---|---|
| Event | A fact that happened |
| Stream | Ordered or partly ordered events |
| Producer | Writes events |
| Consumer | Reads events |
| State | Information kept between events |
| Lag | Work waiting to be consumed |
| Backpressure | Slowing producers when consumers cannot keep up |

- An event should have an ID, type, time, version and useful key
- **Event streaming** keeps a replayable log, while a **work queue** usually distributes jobs

## Deep Dive

**A log is a simple and powerful idea**

A stream platform is, at heart, a file to which you only append, where each record has a position. Writers add at the end. Every reader keeps its own position. Nothing is removed when it is read. From these few rules follow most benefits: many independent readers, replay after a mistake, buffering when a reader is slow, and a common order. If you can derive these from the log, you do not need to memorize them.

**Queue and log**

In a queue a message is a job: a worker takes it, confirms it, and it disappears. Fairness, priorities and individual retries are natural. In a log an event is a fact: many can read it, and it stays. Order and replay are natural, while skipping one difficult record is not. Use a queue to distribute work, a log to distribute facts. Newer Kafka versions add share groups that behave like queues, which shows how useful both are.

**Stream and table are two views**

A table is the latest state. A stream is the history of changes. Apply the changes and you get the table. Record changes to the table and you get the stream. This duality explains CDC, compaction, stream joins and materialized views with one idea. It is a sentence worth saying in interviews.

**What an event should contain**

A unique ID for deduplication, a type and version, the time it happened, the time it was produced, a key for ordering, the producer, and the facts. Name it in the past: OrderPaid, not PayOrder. Include enough that consumers need not call back to the producer, and not everything, because each field becomes a promise and may be personal data.

**Fat and thin events**

A thin event says order 7 changed, and consumers fetch details. They may see a newer state than the event describes, and they all call your service at once. A fat event carries the state, is larger, and needs schema discipline. For data pipelines fat is usually better. A delta, such as plus 5, is compact but is wrong if one is lost or repeated. Full state is self-correcting.

**Backpressure and buffers**

If producers are faster than consumers for long, something grows: lag, memory or disk. A log moves the problem to disk, with a deadline, which is the retention. Backpressure within a processor slows reading, so nothing overflows. If a system has neither, it loses data or crashes.

**State is where the difficulty lives**

Filtering is easy. Counting per customer requires memory of all customers. Joining needs both sides for some time. State must survive a crash, move when you scale, be limited in size, and change with code. When you evaluate a streaming design, ask what the state is, how large, and how it is recovered.

**Latency, throughput and cost**

Batching raises throughput and adds delay. Waiting 20 milliseconds to fill a batch can increase throughput several times. Ask whether a delay of 20 ms, 2 seconds or 2 minutes matters. Each step closer to zero costs more.

**Sizing from first numbers**

50 million events per day at 1 KB are about 580 per second on average, 50 GB per day. At a peak of 5 times that is 2,900 per second and about 3 MB/s. With replication of 3 and 7 days retention you store about 1 TB. That is a small Kafka cluster. Many people imagine that it needs a giant one.

**Failure is normal**

Events are late, repeated, out of order, malformed, or of a new version. A streaming program that handles only the ideal event is a demonstration. Design for each of these five and test them.

**Stream to table, with a repeated and a late event**

```python
def table(events):
    state = {}
    for key, version, value in events:
        if version > state.get(key, (0, None))[0]:
            state[key] = (version, value)
    return {k: v for k, (_, v) in state.items()}

events = [("a", 1, 10), ("b", 1, 5), ("a", 2, 12)]
print(table(events) == table(events + events[:1]) == table(events[::-1]), table(events))
```

**Output:** True {'a': 12, 'b': 5}

**Sizing**

```python
events, kb = 50_000_000, 1
per_second = events / 86_400
print(round(per_second), round(per_second * 5), round(events * kb / 1e6), round(events * kb * 3 * 7 / 1e9, 2))
```

**Output:** 579 2894 50 1.05. Average, peak, GB per day and TB stored.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Native event stream | Kinesis Data Streams | Pub/Sub |
| Kafka | MSK | Managed Service for Apache Kafka |
| Processing | Managed Service for Apache Flink | Dataflow |
| Queue | SQS | Cloud Tasks, Pub/Sub |

## Examples

**Python: an append-only event log**

```python
log = []
for event in [{"id": "e1", "amount": 20}, {"id": "e2", "amount": 30}]:
    log.append(event)

def read(offset):
    return log[offset:]

print(sum(event["amount"] for event in read(0)))
print([event["id"] for event in read(1)])
```

**Output:** 50, then ['e2']. Two readers can use different positions.

**Python: backpressure with a bounded queue**

```python
import asyncio

async def main():
    queue, processed, peak = asyncio.Queue(maxsize=2), [], 0

    async def produce():
        nonlocal peak
        for value in range(5):
            await queue.put(value)
            peak = max(peak, queue.qsize())
        await queue.put(None)

    async def consume():
        while (value := await queue.get()) is not None:
            await asyncio.sleep(0.001)
            processed.append(value)

    await asyncio.gather(produce(), consume())
    print(processed, peak <= 2)

asyncio.run(main())
```

**Output:** [0, 1, 2, 3, 4] True

**Python: rebuild state by replay**

```python
events = [("added", 2), ("removed", 1), ("added", 4)]
stock = sum(quantity if kind == "added" else -quantity for kind, quantity in events)
print(stock)
```

**Output:** 5

## Common Pitfalls

- Saying real time without a latency target
- Assuming a stream has one global order
- Keeping unbounded state
- Having no replay or recovery plan

## Interview Questions

**1. Stream or queue?**

A stream usually keeps events for independent readers and replay. A queue usually distributes work.

**2. What is backpressure?**

A mechanism that limits input when processing cannot keep up.

**3. When is streaming unnecessary?**

When batch meets the required freshness more simply.

## Interview Answers in Depth

**What is the difference between a message queue and an event log?**

**Strong answer:** A queue distributes work: each message goes to one worker and is removed after confirmation. A log keeps ordered facts that several consumers read at their own positions and can replay. I choose by whether I need work distribution with per-message handling, or shared history and order.

**Trap:** saying Kafka is simply a faster queue.

**What would you put in an event?**

**Strong answer:** ID, type, version, event time, key, source and the business facts, with a schema. I use past-tense names, include the state consumers need, avoid unnecessary personal data, and define compatibility rules.

**Follow-up: full state or delta?** Full state with a version is robust against loss and duplicates. Deltas need exactly-once accounting.

**When is streaming a bad idea?**

**Strong answer:** When decisions are daily, the team cannot operate an always-on system, data needs whole-day corrections, or the source delivers once per day. A micro-batch is simpler and cheaper.

## Links

- Batch vs Streaming
- Structured Streaming
