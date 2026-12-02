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

## Links

- Batch vs Streaming
- Structured Streaming
