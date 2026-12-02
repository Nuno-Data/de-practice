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

## Links

- Late and Duplicate Data
- Windowing: Tumbling, Sliding, Session
