# Windowing: Tumbling, Sliding, Session

## Summary

Windows divide a stream into finite groups. Choose a window from the **business question**, then define event time, lateness and how results are updated.

## Key Concepts

| Window | Shape | Example |
|---|---|---|
| Tumbling | Fixed, no overlap | Sales every 5 minutes |
| Hopping | Fixed, may overlap | Last 10 minutes, every 5 |
| Sliding | Relative to events or time | Activity within 10 minutes |
| Session | Separated by inactivity | One website visit |
| Global | One unbounded group | Needs custom triggers |

Products use hopping and sliding terms differently, so confirm the definition.

- Half-open windows include the start and exclude the end
- Triggers decide when results are emitted

## AWS and GCP

| Window | AWS Managed Service for Apache Flink | GCP Dataflow |
|---|---|---|
| Tumbling | Tumbling event-time windows | Fixed windows |
| Overlapping | Hopping or sliding windows | Sliding windows |
| Session | Session windows | Session windows |

## Examples

**Python: tumbling windows**

```python
from collections import Counter

events = [1, 4, 5, 9, 10]
print(sorted(Counter(event // 5 * 5 for event in events).items()))
```

**Output:** [(0, 2), (5, 2), (10, 1)]

**Python: overlapping windows**

```python
def windows(time, size=10, step=5):
    start = time // step * step
    return sorted(s for s in range(start - size + step, start + 1, step) if s <= time < s + size)

print(windows(12))
```

**Output:** [5, 10], so the event belongs to [5, 15) and [10, 20)

**Python: session windows**

```python
sessions = []
for event in [0, 5, 12, 40, 45]:
    if not sessions or event - sessions[-1][-1] > 10:
        sessions.append([])
    sessions[-1].append(event)
print(sessions)
```

**Output:** [[0, 5, 12], [40, 45]]

**SQL: tumbling five-minute totals**

```sql
CREATE TABLE sales (sold_at TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-01 10:01:00', 10), ('2026-01-01 10:04:00', 20), ('2026-01-01 10:07:00', 5);
SELECT STRFTIME('%H:%M', CAST(STRFTIME('%s', sold_at) AS INTEGER) / 300 * 300, 'unixepoch') AS start, SUM(amount)
FROM sales GROUP BY start ORDER BY start;
```

**Result:** 10:00 is 30, and 10:05 is 5.

**Flink SQL: tumbling window**

```text
SELECT window_start, city, SUM(amount) AS revenue
FROM TABLE(TUMBLE(TABLE sales, DESCRIPTOR(event_time), INTERVAL '5' MINUTES))
GROUP BY window_start, window_end, city;
```

## Common Pitfalls

- Assuming windows start at application startup
- Double counting overlapping windows
- Using one session gap for every behavior
- Emitting final results without a late-data policy

## Interview Questions

**1. Tumbling or hopping?**

Tumbling windows do not overlap. Hopping windows can.

**2. How does a session window close?**

After the configured period of inactivity and relevant watermark progress.

**3. What is a trigger?**

A rule for when a window emits a result.

## Links

- Event Time, Processing Time and Watermarks
- Common Patterns: Deduplication, Gaps and Islands, Running Totals
