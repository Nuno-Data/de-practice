# Retries, Catchup and Backfills

## Summary

**Retries** repeat a failed task. **Catchup** creates missed scheduled runs. **Backfills** deliberately process historical runs. All three need idempotent work.

## Key Concepts

| Control | Purpose |
|---|---|
| retries | Number of automatic attempts after the first |
| retry_delay | Wait between attempts |
| execution_timeout | Limit one attempt |
| catchup | Create missed schedules |
| max_active_runs | Limit parallel runs |
| pool | Limit access to a resource |

- Set catchup explicitly because defaults and deployment settings can differ
- A backfill can ask whether completed runs should be reprocessed

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed retries | MWAA, Step Functions | Managed Service for Apache Airflow, Workflows |
| Protect a database | Pool or RDS Proxy | Pool and connection controls |
| Historical compute | Glue, EMR, Redshift | Dataflow, Spark, BigQuery |

## Examples

**Python: list missed intervals**

```python
from datetime import date, timedelta

start, today = date(2026, 1, 1), date(2026, 1, 6)
completed = {date(2026, 1, 1), date(2026, 1, 3)}
missing = [start + timedelta(days=n) for n in range((today - start).days) if start + timedelta(days=n) not in completed]
print([day.isoformat() for day in missing])
```

**Output:** January 2, 4 and 5

**Python: limit simultaneous backfills**

```python
import asyncio

async def main():
    limit, active, peak = asyncio.Semaphore(2), 0, 0

    async def run(day):
        nonlocal active, peak
        async with limit:
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1

    await asyncio.gather(*(run(day) for day in range(6)))
    print(peak)

asyncio.run(main())
```

**Output:** 2

**Python: calculate retry waits**

```python
base, maximum = 60, 300
print([min(maximum, base * 2 ** attempt) for attempt in range(5)])
```

**Output:** [60, 120, 240, 300, 300] seconds before jitter

**SQL: choose which runs to reprocess**

```sql
CREATE TABLE runs (day TEXT PRIMARY KEY, status TEXT);
INSERT INTO runs VALUES ('2026-01-01', 'success'), ('2026-01-02', 'failed'), ('2026-01-03', 'missing');
SELECT day FROM runs WHERE status IN ('failed', 'missing') ORDER BY day;
```

**Result:** January 2 and 3

**Airflow task controls**

```text
from airflow.sdk import task
from pendulum import duration

@task(
    retries=3,
    retry_delay=duration(minutes=2),
    retry_exponential_backoff=True,
    max_retry_delay=duration(minutes=15),
    execution_timeout=duration(minutes=30),
    pool="warehouse",
)
def load():
    print("idempotent load")
```

**Airflow 3 backfill**

```text
airflow backfill create --dag-id daily_sales --from-date 2026-01-01 --to-date 2026-01-31 --max-active-runs 2 --reprocess-behavior failed
```

Check the installed version's help before running a production backfill.

## Common Pitfalls

- Retrying permanent errors
- Enabling catchup with a very old start date by accident
- Backfilling non-idempotent tasks
- Letting history consume all live capacity

## Interview Questions

**1. Retry, catchup or backfill?**

Retry repeats a task, catchup creates missed schedules, and backfill requests historical runs.

**2. How do you protect a source during backfill?**

Use pools, limited runs, chunks and off-peak capacity.

**3. What does retries=3 mean?**

Up to three more attempts after the first failure.

## Links

- Backfills
- Idempotency and Reprocessing
