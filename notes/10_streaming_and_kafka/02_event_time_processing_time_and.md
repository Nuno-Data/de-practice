# Event Time, Processing Time and Watermarks

## Summary

**Event time** is when something happened. **Processing time** is when a system handled it. A **watermark** estimates how complete event time is.

## Key Concepts

| Time | Use |
|---|---|
| Event time | Business results |
| Ingestion time | Audit and delay |
| Processing time | Operational timing |

- A watermark is an estimate, not proof that every earlier event arrived
- With several inputs, the slowest input often holds back progress
- Idle inputs need a defined policy
- Allowed lateness balances correctness, delay and state size

## Deep Dive

**The problem in one story**

A user plays a game in the underground. Scores are created at 8:00 and reach the server at 9:30. In which hour do they belong? For a business result, 8:00. For the operator who watches server load, 9:30. Neither is wrong. They answer different questions, so a pipeline must choose openly.

**Why processing time is tempting and dangerous**

It needs no waiting and no memory. But results depend on when the job ran. After an outage, all delayed events fall into the hour of recovery, and the chart shows a hole and a peak that never happened. A replay of last month puts everything into today. If results must be reproducible, use event time.

**The watermark is a claim**

A watermark of 10:00 says: I believe that I have seen all events before 10:00. A usual way to calculate it is the maximum event time seen minus a delay, for example 15 minutes. It is a heuristic. An event can still come later, and then it is late with respect to the watermark. Perfect watermarks exist only if the source guarantees order.

**The triangle**

Choose a large delay: results are more complete, later, and state is larger. Choose a small one: results are quick, and more late events are lost or must be corrected. You cannot have quick, complete and cheap at once. Look at the real distribution: if 99 percent arrive within 2 minutes and 99.9 within 3 hours, a delay of 5 minutes plus a nightly correction is often a better design than a delay of 3 hours.

**What to do with late events**

1. Drop them and count them
1. Update the window that was already published, within an allowed lateness
1. Send them to a side output for a batch correction

Dropping without counting is the only wrong answer. Updating requires that consumers of the result accept changes.

**The slowest input decides**

With several partitions or sources, the watermark is the minimum. If one partition receives no events, its time stands still, and all windows wait for ever. This is the idle source problem, one of the most common production mysteries: the job runs, no errors, no output. Mark idle sources as idle after a timeout, or send heartbeats.

**A bad clock in one device**

If the watermark is the maximum minus a delay, one device with a date in 2035 moves it ten years ahead, and everything after is late. Validate event times against arrival, limit the future to a few minutes, and quarantine the rest. This is the opposite failure, and equally common.

**Watermarks and state**

When the watermark passes the end of a window, the state can be removed. Without a watermark, an aggregation or a join between streams keeps all for ever until memory is exhausted. In Spark, the watermark is also what allows append output mode. So a watermark is not only for correctness, but for survival.

**Global and per-key progress**

Watermarks are normally per partition, not per customer. A customer whose phone is offline for a day is late for the global watermark. If that matters, handle it in business logic.

**Testing time**

Do not use the real clock. Create events with chosen times in strange orders, advance the watermark deliberately, and check the results: in order, out of order, exactly at the border, late within the limit, too late, a future time, an idle partition. Seven tests that cover most failures.

**Watermark, late events and a bad clock**

```python
def run(events, delay, future_limit=None):
    high, late, rejected = 0, 0, 0
    for arrived, happened in events:
        if future_limit is not None and happened > arrived + future_limit:
            rejected += 1
            continue
        if happened < high - delay:
            late += 1
        high = max(high, happened)
    return {"late": late, "rejected": rejected}

events = [(10, 10), (12, 11), (13, 9999), (14, 13), (15, 5), (16, 15)]
print(run(events, delay=5), run(events, delay=5, future_limit=2), run(events, delay=10, future_limit=2))
```

**Output:** {'late': 3, 'rejected': 0} {'late': 1, 'rejected': 1} {'late': 0, 'rejected': 1}

**The slowest partition holds everything**

```python
def watermark(partitions, now, idle_after):
    active = [p["time"] for p in partitions if now - p["seen"] <= idle_after]
    return min(active) if active else None

partitions = [{"time": 100, "seen": 100}, {"time": 98, "seen": 99}, {"time": 20, "seen": 20}]
print(min(p["time"] for p in partitions), watermark(partitions, now=101, idle_after=30))
```

**Output:** 20 98

## AWS and GCP

| Feature | AWS Managed Service for Apache Flink | GCP Dataflow |
|---|---|---|
| Event time | Yes | Yes |
| Watermarks | Application-defined or source-supported | Source and pipeline watermarks |
| Late data | Allowed lateness and side outputs | Allowed lateness and triggers |

## Examples

**Python: measure delay**

```python
from datetime import datetime

event = datetime.fromisoformat("2026-01-01T10:00:00+00:00")
processed = datetime.fromisoformat("2026-01-01T10:02:30+00:00")
print((processed - event).total_seconds())
```

**Output:** 150.0 seconds

**Python: advance a bounded-lateness watermark**

```python
maximum, lateness, result = None, 5, []
for event_time in [10, 20, 18, 30, 19]:
    watermark = None if maximum is None else maximum - lateness
    result.append((event_time, "late" if watermark is not None and event_time < watermark else "accept"))
    maximum = event_time if maximum is None else max(maximum, event_time)
print(result)
```

**Output:** only event 19 is late.

**Python: combine partition watermarks**

```python
watermarks = {"p0": 100, "p1": 70, "p2": 95}
idle = {"p1"}
print(min(watermarks.values()))
print(min(value for name, value in watermarks.items() if name not in idle))
```

**Output:** 70, then 95 when idle p1 is excluded by policy

**SQL: find late arrivals**

```sql
CREATE TABLE events (id INTEGER, event_time TEXT, received_time TEXT);
INSERT INTO events VALUES (1, '2026-01-01 10:00:00', '2026-01-01 10:01:00'), (2, '2026-01-01 10:00:00', '2026-01-01 10:20:00');
SELECT id FROM events WHERE JULIANDAY(received_time) - JULIANDAY(event_time) > 10.0 / 1440;
```

**Result:** 2

## Common Pitfalls

- Treating arrival time as event time
- Choosing lateness without measuring delays
- Letting one idle partition stop progress
- Dropping late data without recording it

## Interview Questions

**1. Event or processing time?**

Event time describes the business event. Processing time describes when the system handled it.

**2. What is a watermark?**

An estimate of event-time progress used for results and state cleanup.

**3. What happens to late data?**

Accept a correction, send it elsewhere, reprocess it or drop it according to policy.

## Interview Answers in Depth

**What is a watermark?**

**Strong answer:** An estimate of event-time progress: events older than it are not expected any more. It decides when a window can be closed and when state can be removed. A longer delay gives completeness with more latency and state. Late events need an explicit policy.

**Trap:** saying it guarantees that all data has arrived.

**Your windowed job produces no output, but there are no errors. Why?**

**Strong answer:** The watermark probably does not advance: an idle partition, no new events after the window, wrong timestamp field or unit, such as seconds read as milliseconds, or an output mode that emits only when closed. I look at the watermark per source and input rates.

**Follow-up: and if most events are dropped as late?** One event with a future time may have moved the watermark.

**How do you choose the allowed lateness?**

**Strong answer:** I measure the delay between event and arrival by source, choose a percentile with the business, calculate the state this requires, and correct the remainder in batch. I monitor the number of late events and adjust.

## Links

- Late and Duplicate Data
- Windowing: Tumbling, Sliding, Session
