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

## Deep Dive

**Why windows exist**

You cannot sum an endless stream, as the sum never ends. A window makes a finite question: how much between 10:00 and 10:05? Choosing it is a business decision, since the same events give different answers.

**Tumbling**

Fixed and without overlap. Each event belongs to exactly one, so totals add up to the whole. Good for reports and billing. Its weakness is the border: 50 errors at 10:04:59 and 50 at 10:05:01 are two quiet windows, although 100 occurred in two seconds.

**Hopping or sliding**

A window of 10 minutes every 1 minute. Each event belongs to ten windows, so state and output are ten times larger, and the totals cannot be added. It detects the border case. Good for alerts and moving averages.

**Session**

A period of activity ended by a gap, for example 30 minutes. The length depends on data. An event that arrives late can join two sessions into one, so previously emitted results must be withdrawn. One user who never stops, perhaps a bot, makes an endless session: set a maximum.

**Global windows with triggers**

Everything in one window, and a trigger decides when to emit: every 100 events or each minute. It is needed for special logic, and it is easy to make state that grows for ever.

**Window, watermark, trigger, accumulation**

The four questions from the Beam model are a splendid structure for an interview: What is calculated? Where in event time? When in processing time is it emitted? How do later results relate to earlier ones? An early result each minute, a final one when the watermark passes, and corrections for an hour is one complete answer.

**Discarding, accumulating, retracting**

If a window emits 5 and then two more events arrive, the next output can be 2, or 7, or minus 5 followed by plus 7. A consumer that sums outputs needs the first or third. A consumer that overwrites by key needs the second. Mixing them gives 12 rather than 7. This is a real bug and a fine interview detail.

**Writing window results**

Use the window start and key as the primary key in the target and upsert. Then repeated and corrected emissions are harmless. Include a flag for provisional or final.

**Alignment and zones**

Tumbling windows normally align to the epoch in UTC. A daily window in UTC is not the business day in Lisbon in summer. Use an offset that respects the zone, and remember that a local day may have 23 or 25 hours.

**Aligned windows cause peaks**

All keys close at 10:05:00, and produce a burst of output and calls to the target. With millions of keys, spread by small offsets where the business allows it.

**Memory calculation**

One million keys, a 10-minute window every minute, 100 bytes each: 10 windows x 1 million x 100 B = 1 GB plus overhead. With 24 hours every minute it is 1,440 windows and 144 GB. Pre-aggregate per minute and combine, or use an approximate structure. For distinct users, HyperLogLog needs kilobytes for each window, with an error of about one or two percent.

**Percentiles do not combine**

You cannot average the p95 of twelve five-minute windows to obtain the p95 of the hour. Counts and sums combine, averages do if you keep both, and quantiles need a mergeable sketch.

**The same events, three answers**

```sql
CREATE TABLE e AS SELECT * FROM (VALUES (1), (4), (5), (6), (30), (31)) AS t(m);
SELECT 'tumbling 5' AS kind, MAX(n) AS busiest FROM (SELECT m // 5, COUNT(*) AS n FROM e GROUP BY ALL)
UNION ALL
SELECT 'hopping 5 every 1', MAX(n) FROM (SELECT s, COUNT(*) AS n FROM e, range(0, 40) AS r(s) WHERE m >= s AND m < s + 5 GROUP BY s)
UNION ALL
SELECT 'session gap 10', MAX(n) FROM (SELECT g, COUNT(*) AS n FROM (SELECT m, SUM(new) OVER (ORDER BY m) AS g FROM (SELECT m, CASE WHEN m - LAG(m) OVER (ORDER BY m) > 10 THEN 1 ELSE 0 END AS new FROM e)) GROUP BY g)
ORDER BY kind;
```

**Result:** hopping 3, session 4, tumbling 2

**Accumulating results must not be summed**

```python
emitted = [5, 7]
sink = {}
for value in emitted:
    sink["10:00"] = value
print(sum(emitted), sink["10:00"])
```

**Output:** 12 7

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

## Interview Answers in Depth

**Which window would you use to detect more than 100 failed logins in 5 minutes?**

**Strong answer:** A hopping window of 5 minutes with a small step, or a per-user sliding count, because tumbling misses bursts across a border. I key by user or IP, watch state size, use event time with a small delay, and suppress repeated alerts.

**Trap:** a tumbling window with no mention of the border.

**How does late data affect session windows?**

**Strong answer:** A late event can extend or join sessions, so emitted sessions change. I use an identifier that allows replacement, emit with retraction or upsert, limit lateness, and set a maximum session length.

**How do you count distinct users over 24 hours, updated every minute?**

**Strong answer:** Exact counting needs large state. I keep HyperLogLog sketches per minute and merge 1,440 of them, accepting a small error, or exact counts in batch for the official number.

**Follow-up: why not add the counts per minute?** The same user appears in many minutes.

## Links

- Event Time, Processing Time and Watermarks
- Common Patterns: Deduplication, Gaps and Islands, Running Totals
