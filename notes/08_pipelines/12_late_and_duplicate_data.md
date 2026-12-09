# Late and Duplicate Data

## Summary

Late and duplicate records are normal in distributed pipelines. Define **event identity, event time, correction rules and how long to wait**.

## Key Concepts

| Problem | Common handling |
|---|---|
| Exact duplicate | Unique event ID |
| Repeated business update | Version-based upsert |
| Late event | Reopen a window or send a correction |
| Out-of-order update | Compare source version |
| Same event with different content | Quarantine or apply a conflict rule |

- Event time differs from ingestion time
- A lateness limit balances completeness, state and freshness

## Deep Dive

**Why both are normal**

Phones go offline, services retry, partners resend files, queues deliver at least once, and clocks are wrong. Treating late and duplicate data as exceptions leads to fragile systems. Treat them as two ordinary properties of every input, and ask for numbers: how late, how often, how many copies?

**Measure lateness before choosing a rule**

Compute ingestion time minus event time, and look at percentiles. If 99 percent arrive within 5 minutes, 99.9 percent within 2 hours, and a few after 3 days, you can make a reasoned decision. A 2-hour wait covers almost everything, and a daily correction handles the rest. Without the distribution, any number is a guess.

**Three clocks**

Event time is when it happened, according to the device. Ingestion time is when you received it. Processing time is when you computed. Device clocks can be wrong by years, so check for events from the future or the distant past, and decide whether to clamp, quarantine or trust. Store all the times: you will need ingestion time to know what changed since the last run, and event time to place it in the right day.

**Choosing what to do with late data**

| Policy | Suits |
|---|---|
| Wait, then publish once | Reports where revision is unacceptable |
| Publish early, correct later | Dashboards and operations |
| Fixed look-back recompute | Most daily pipelines |
| Adjusting entries | Finance and closed periods |
| Drop and count | Low-value telemetry |

Waiting trades freshness for completeness. Publishing early trades stability for freshness. Tell users which numbers are provisional, or they will think the system is broken when yesterday's value changes.

**Recompute by affected period**

Use ingestion time to find new arrivals, extract the distinct event dates they touch, rebuild those dates completely and replace them. It handles any lateness at a cost proportional to what changed. Protect it from a flood: if a partner resends two years, 730 dates are affected, and you want that as a planned backfill.

**What is a duplicate?**

- The same message delivered twice: same event ID
- The same event sent twice by the producer: different message IDs, same business content
- The same real fact reported by two systems: different in every ID
- A legitimate repetition: two identical purchases

The first is solved by message ID. The second needs a producer-generated event ID, created once, before any retry. The third needs matching. The fourth must not be removed. Deduplicating by all columns removes the fourth together with the others.

**Where to create the ID**

Only the producer knows that its second attempt is the same event. If the ID is generated on receipt, retries get different IDs, and no later system can repair it. Make a stable ID part of the contract.

**Conflicting duplicates**

Two records with the same ID and different content are not duplicates. They are a correction, a bug or a collision. If there is a version, keep the newest. If not, quarantine and investigate. Silently keeping the first hides a producer problem.

**Deduplication at scale**

In batch, partition by a window that covers possible repetition and use a ranking. In streaming, keep recent IDs in state with an expiry based on the watermark. For the long tail, a unique key or MERGE at the target is the final protection. A probabilistic filter can save memory, but false positives would drop real events, so use it only to decide whether an exact check is needed.

**Effects on joins and sessions**

A late click may join two sessions into one. A late order may arrive after its payment. A late customer record may leave facts without attributes. Each needs a rule, such as recomputing the affected user or updating an inferred dimension member.

**Monitor**

Track the lateness percentiles, the duplicate rate, dropped and quarantined counts, and the number of affected periods per run. A sudden change in the duplicate rate usually means that a producer released something.

**Choose a wait from the distribution**

```sql
CREATE TABLE lateness AS SELECT CASE WHEN range < 990 THEN 5 WHEN range < 999 THEN 120 ELSE 4320 END AS minutes FROM range(1000);

SELECT COUNT(*) FILTER (WHERE minutes <= 5) / 10.0 AS pct_in_5_min,
       COUNT(*) FILTER (WHERE minutes <= 120) / 10.0 AS pct_in_2_hours,
       MAX(minutes) / 1440 AS max_days
FROM lateness;
```

**Result:** 99.0 percent in 5 minutes, 99.9 percent in 2 hours, and the latest after 3 days. A 2-hour wait plus a correction process covers everything.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Stream handling | Managed Service for Apache Flink | Dataflow |
| Deduplicate storage | DynamoDB conditions | Bigtable or Firestore with careful keys |
| Warehouse correction | Redshift MERGE | BigQuery MERGE |

## Examples

**SQL: remove exact duplicates**

```sql
CREATE TABLE events (event_id TEXT, event_time TEXT, amount REAL, ingested_at TEXT);
INSERT INTO events VALUES ('e1', '2026-01-01', 20, '10:00'), ('e1', '2026-01-01', 20, '10:05'), ('e2', '2026-01-01', 30, '10:06');
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at) AS rn FROM events
)
SELECT COUNT(*), SUM(amount) FROM ranked WHERE rn = 1;
```

**Result:** 2 events totaling 50

**SQL: find conflicting duplicates**

```sql
INSERT INTO events VALUES ('e2', '2026-01-01', 99, '10:07');
SELECT event_id, COUNT(DISTINCT amount) AS versions FROM events
GROUP BY event_id HAVING COUNT(DISTINCT amount) > 1;
```

**Result:** e2 has 2 versions.

**SQL: recompute affected dates**

```sql
CREATE TABLE late_orders (id INTEGER PRIMARY KEY, order_date TEXT, total REAL, ingested_date TEXT);
CREATE TABLE daily_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO late_orders VALUES (1, '2026-01-01', 20, '2026-01-01'), (2, '2026-01-01', 30, '2026-01-03');
INSERT INTO daily_sales VALUES ('2026-01-01', 20);
WITH affected AS (SELECT DISTINCT order_date AS day FROM late_orders WHERE ingested_date = '2026-01-03'),
rebuilt AS (
    SELECT o.order_date AS day, SUM(o.total) AS total
    FROM late_orders AS o JOIN affected AS a ON a.day = o.order_date GROUP BY o.order_date
)
INSERT INTO daily_sales SELECT day, total FROM rebuilt WHERE true
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_sales;
```

**Result:** January 1 changes to 50.

**Python: decide whether an event is late**

```python
from datetime import datetime, timedelta

events = [datetime(2026, 1, 1, 10, 0), datetime(2026, 1, 1, 10, 20), datetime(2026, 1, 1, 10, 5)]
max_seen = datetime.min
decisions = []
for event_time in events:
    watermark = max_seen - timedelta(minutes=10) if max_seen != datetime.min else datetime.min
    decisions.append("late" if event_time < watermark else "accept")
    max_seen = max(max_seen, event_time)
print(decisions)
```

**Output:** ['accept', 'accept', 'late']. This is a simplified watermark.

## Common Pitfalls

- Using ingestion time when business event time is needed
- Deduplicating by too few columns
- Dropping late data without measuring it
- Keeping deduplication state forever

## Interview Questions

**1. How do you deduplicate events?**

Use a stable ID, define conflicts, keep suitable state and make output idempotent.

**2. How do you handle late data?**

Accept within a defined period, correct affected results and record exceptions.

**3. Why keep ingestion time?**

For audit, incremental reads and delay measurement.

## Interview Answers in Depth

**How do you handle late-arriving data?**

**Strong answer:** I measure lateness, agree with users on freshness against completeness, and store event and ingestion time. Typically I publish, then recompute the affected event dates found by ingestion time, replacing them atomically. I mark recent results as provisional and send very late data through a controlled correction.

**Follow-up: the period is financially closed.** Then I post an adjustment instead of changing it.

**Trap:** filtering the daily load by event date only.

**How do you remove duplicates from an event stream?**

**Strong answer:** First I define duplicate. I require a producer-generated event ID, deduplicate within a state window, and enforce uniqueness at the sink. I quarantine equal IDs with different content, and I do not use all-column equality, because identical real events exist.

**The duplicate rate jumped from 0.1 to 8 percent. What do you do?**

**Strong answer:** I confirm that the deduplication is holding and totals are right, then look at which producer, version and time it began. Typical causes are a retry without a stable ID, a resend, or a consumer that fails before acknowledging. I fix the source and reconcile the affected period.

## Links

- Batch vs Streaming
- Event Time, Processing Time and Watermarks
