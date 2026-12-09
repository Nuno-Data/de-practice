# Backfills

## Summary

A backfill processes historical data. Treat it as a **controlled production change**, with boundaries, isolation, checks and a recovery plan.

## Key Concepts

| Step | Question |
|---|---|
| Scope | Which dates and outputs change? |
| Version | Which code and reference data are used? |
| Isolate | How are live users protected? |
| Throttle | How is load limited? |
| Validate | What proves correctness? |
| Publish | How is the result switched? |
| Recover | How can it be reversed? |

- Prefer independent, restartable chunks
- Reserve capacity for normal loads
- Decide whether history uses old or current business rules

## Deep Dive

**A backfill is a production change with a time machine**

You will overwrite results people have already used. So a backfill is not only a technical run. It is a decision about what the past should say. Before code, settle three things: why, which period, and whether the past should follow today's rules or the rules of that time.

**Which rules?**

Suppose the tax rate changed in March and you rebuild January. Using today's rate would be wrong. But if you are fixing a wrong definition of active customer, you want the new definition everywhere. Often both are true in one job: new logic, with historical reference values. This is why reference data needs validity dates, and why a job should never read the current exchange rate for an old day.

**Can you still read the past?**

Source retention, deleted records, overwritten values, changed schemas, expired tokens and archived storage can each make the past unavailable. Check a sample of the oldest, the newest and a difficult period before promising a date. If the source cannot provide it, the raw layer is your only chance, which is the best argument for having one.

**Plan with arithmetic**

Three years are about 1,095 days. If one day takes 4 minutes and you run 5 in parallel, the total is about 15 hours, plus failures. Cost scales with the work, not with the parallelism. Then ask what those 5 parallel jobs do to the source, the warehouse and the nightly schedule. Leave capacity for normal work, and pause the backfill when it is at risk.

**Independent, restartable chunks**

Split by the partition of the output, so that each chunk replaces exactly what it owns. Track each chunk as ready, running, done or failed. A backfill that fails at chunk 700 then continues at 700. Chunks with dependencies between days, such as running balances, must be ordered, or redesigned to compute from an opening balance.

**Order: newest first or oldest first?**

Newest first gives users the most valuable data early, and lets you find problems on recent, familiar data. Oldest first is required when each day builds on the previous one. Choose deliberately.

**Shadow first**

Write to a separate table. Compare with the current one: row counts, totals per month, number of changed keys, the largest differences. Every large difference should have an explanation before publication. Then switch with a view, a table swap or a partition exchange, and keep the old version until the new one is trusted.

**Protect downstream systems**

A backfill touches old partitions, and incremental consumers may treat them as new: alerts fire, emails are sent, models retrain, caches reload. List the consumers, notify them, disable side effects, and decide whether downstream tables need their own backfill. Remember that updated_at columns will change.

**Validation beyond counts**

Check totals against an independent source, such as finance reports, check known special days, check that periods outside the range are unchanged, and sample individual records end to end. If numbers that were already published change, prepare a short note with the reason and size of the change.

**Rollback**

Know how to return before you start: time travel with enough retention, a copy of the affected partitions, or the old table behind the view. Test it. Table maintenance that removes old versions during the backfill can take away your exit.

**After**

Record what was rebuilt, with which code and why. Remove the temporary capacity and tables. Ask what would make the next one easier: parameters, better partitions, kept raw data.

**Time, cost and safety**

```python
import math

def plan(days, minutes, parallel, retry_rate, cost_per_minute):
    runs = days * (1 + retry_rate)
    hours = math.ceil(runs / parallel) * minutes / 60
    return round(hours, 1), round(runs * minutes * cost_per_minute, 2)

print(plan(1095, 4, 5, 0.05, 0.1), plan(1095, 4, 10, 0.05, 0.1))
```

**Output:** (15.3, 459.9) and (7.7, 459.9). With invented prices, double parallelism halves the time, and the compute cost stays the same.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Coordinate ranges | MWAA, Step Functions Map | Managed Service for Apache Airflow, Workflows |
| Isolated compute | Separate Redshift or EMR workload | Separate BigQuery reservation or Spark workload |
| Track cost | Cost Explorer, CloudWatch | Cloud Billing, Cloud Monitoring |

## Examples

**Python: split a date range**

```python
from datetime import date, timedelta

def chunks(start, end, days):
    while start < end:
        finish = min(start + timedelta(days=days), end)
        yield start, finish
        start = finish

result = list(chunks(date(2026, 1, 1), date(2026, 1, 11), 4))
print([(a.isoformat(), b.isoformat()) for a, b in result])
```

**Output:** January 1 to 5, 5 to 9, and 9 to 11

**SQL: track restartable chunks**

```sql
CREATE TABLE backfill_chunks (start_day TEXT PRIMARY KEY, end_day TEXT, status TEXT);
INSERT INTO backfill_chunks VALUES ('2026-01-01', '2026-01-05', 'done'), ('2026-01-05', '2026-01-09', 'failed'), ('2026-01-09', '2026-01-11', 'ready');
SELECT start_day, end_day FROM backfill_chunks WHERE status <> 'done' ORDER BY start_day;
```

**Result:** the failed and ready chunks remain.

**SQL: compare a shadow result**

```sql
CREATE TABLE current_sales (day TEXT PRIMARY KEY, total REAL);
CREATE TABLE rebuilt_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO current_sales VALUES ('2026-01-01', 10), ('2026-01-02', 20);
INSERT INTO rebuilt_sales VALUES ('2026-01-01', 10), ('2026-01-02', 25);
SELECT c.day, c.total AS old_total, r.total AS new_total
FROM current_sales AS c JOIN rebuilt_sales AS r ON r.day = c.day
WHERE c.total <> r.total;
```

**Result:** January 2 changes from 20 to 25.

**Python: estimate time and cost**

```python
partitions, minutes_each, workers, cost_per_worker_hour = 365, 6, 5, 2
hours = partitions * minutes_each / workers / 60
print(round(hours, 1), round(hours * workers * cost_per_worker_hour, 2))
```

**Output:** 7.3 hours and 73.0 in the example currency, before retries and overhead

## Common Pitfalls

- Running years of data without a small trial
- Competing with live workloads
- Overwriting good history before checking
- Triggering alerts or external messages for historical events

## Interview Questions

**1. How do you plan a backfill?**

Define scope, version, isolation, chunks, checks, publication, cost and recovery.

**2. How do you make it restartable?**

Track independent chunks and use idempotent outputs.

**3. Why use a shadow table?**

To compare the rebuilt result without affecting consumers.

## Interview Answers in Depth

**How would you backfill two years of a daily pipeline?**

**Strong answer:** I define the reason, period and rules, check that source or raw data is available, and estimate time, cost and load from a trial week. I run independent daily chunks into a shadow table with limited concurrency and tracked status, without starving daily runs. I compare with the current data, explain differences, notify consumers, publish atomically, and keep a tested rollback.

**Follow-up: each day depends on the previous.** I run in order, or compute opening balances per month so that months can run in parallel.

**Trap:** setting catchup to true with a two-year-old start date and hoping.

**A backfill changed numbers that were already reported. Is that a problem?**

**Strong answer:** It depends on the policy for restating. I involve the owner before publishing, show the size and reason of the change, keep the previous version, and label the new one. In finance, adjustments may be required instead of rewriting.

**How do you stop a backfill from hurting production?**

**Strong answer:** Separate compute or a low-priority queue, limited concurrency, source throttling, off-peak windows, monitoring of the daily pipelines, and an automatic pause.

## Links

- Retries, Catchup and Backfills
- Cloud Cost Basics and FinOps
