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

## Links

- Retries, Catchup and Backfills
- Cloud Cost Basics and FinOps
