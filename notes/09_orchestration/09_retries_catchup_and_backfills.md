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

## Deep Dive

**Three words for repetition**

A retry repeats an attempt that failed. Catchup creates the runs that time has passed over. A backfill processes history on purpose. They share one requirement: a run for an interval can be repeated without harm. If you build that first, all three become routine.

**Which errors deserve a retry**

Network problems, throttling, temporary unavailability and lost workers. Not wrong SQL, missing permission, or failed validation. A task that fails for a permanent reason with five retries and growing delays tells you about it an hour too late. Raise the specific exception that stops retries for permanent errors.

**Growing delays with randomness**

If 200 tasks fail at the same moment and all retry after 5 minutes, the source is overloaded again. Exponential growth with a maximum and jitter spreads them. Total retry time must fit the deadline: 5 retries at 10, 20, 40, 80 and 160 minutes take more than 5 hours.

**Retries at several levels**

A client that retries 3 times, in a task that retries 3 times, in a DAG someone restarts. The service sees many times more load than expected. Decide which level is responsible.

**Timeout before retry**

A task that hangs never fails, so it is never retried. execution_timeout converts hanging into failing. Choose by run-time distribution, for example twice the slowest normal run, and review when data grows.

**The idempotent write**

Replace the partition, merge by key, or write to a path from the run and publish atomically. An INSERT without protection doubles data after a retry that happened because the confirmation was lost. The worst case is a task that does two things: the first succeeded, the second failed, and the retry repeats both. Split it, or protect the first.

**Catchup with care**

A new DAG with a start date three years ago and catchup on creates over 1,000 runs. They may overload the source, delete recent partitions, or send 1,000 emails. Set it explicitly, and limit active runs. Some tasks, such as sending a message, should run only for the latest interval.

**Planning a backfill**

1. Why, which intervals, which outputs, who is affected?
1. Is the source still available for that history, and was its schema different?
1. Which code version? Today's logic or that of the time?
1. How long and how expensive? Test on three intervals
1. Write to a separate place, compare, then publish
1. Limit parallelism and protect daily work
1. Record progress, and tell users before and after

That list is an excellent answer for the question how would you reprocess two years.

**Arithmetic**

730 days at 12 minutes each, four in parallel, take about 36.5 hours. With 8 in parallel 18, if the source allows it. Doing a month in one query may be far quicker than 30 daily ones, if your code accepts a range.

**Order and dependence**

If day N needs the result of day N-1, such as balances or slowly changing history, the backfill must be sequential. Design with independent intervals if possible. Where it is not, use depends_on_past and a checkpoint.

**Downstream**

Reprocessing a base table makes all derived ones wrong until they are rebuilt. Use lineage to find them, rebuild in order, and publish together or explain the mixture.

**Reprocessing history with today's reference data**

A backfill joining yesterday's orders to the current customer table rewrites the past. If the report should show what was known then, join historical versions.

**A lost confirmation, twice**

```python
def run(write, attempts=2):
    for attempt in range(attempts):
        write()
        if attempt:
            return

appended = []
run(lambda: appended.extend([10, 20]))
partition = {}
run(lambda: partition.__setitem__("2026-01-01", [10, 20]))
print(sum(appended), sum(partition["2026-01-01"]))
```

**Output:** 60 30. The append doubled the total, the partition replacement did not.

**How long will it take?**

```python
runs, minutes = 730, 12
print([round(runs * minutes / p / 60, 1) for p in (1, 4, 8)])
print(sum(10 * 2 ** i for i in range(5)), "minutes of retry delays")
```

**Output:** [146.0, 36.5, 18.2], then 310 minutes of retry delays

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

## Interview Answers in Depth

**How would you reprocess two years of data?**

**Strong answer:** I clarify the reason and scope, check source availability and old schemas, choose the code version, test on a few intervals, and estimate time and cost. I write to a separate table or snapshot, with limited parallelism in its own pool, compare totals with the current data, publish atomically, rebuild downstream in order and communicate. Progress is recorded, so it can continue after a failure.

**Trap:** clearing 730 runs in the interface and hoping.

**A retry created duplicates. How do you fix and prevent it?**

**Strong answer:** I stop the pipeline, measure the affected intervals, rebuild from raw or deduplicate by key with verified totals, and tell users. To prevent it I use replace or merge by key, an operation ID, and a test that runs the task twice and interrupts between steps.

**Which errors should not be retried?**

**Strong answer:** Permanent ones: permission, syntax, contract violations, missing configuration. They need a human, so fail fast. For unknown outcomes after a timeout, I check the state before repeating.

**Follow-up: and data quality failures?** Retrying helps only if the data was incomplete and may arrive. Otherwise stop and alert the owner.

## Links

- Backfills
- Idempotency and Reprocessing
