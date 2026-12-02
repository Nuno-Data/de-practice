# Scheduling, Intervals and Time Zones

## Summary

A schedule defines **when a run starts**. A data interval defines **which data it covers**. Keep these ideas separate and make the time zone explicit.

## Key Concepts

| Term | Meaning |
|---|---|
| Logical date | Orchestrator's date label for a run |
| Data interval | Start and end of covered data |
| Run-after time | Earliest permitted start |
| Cron | Calendar expression |
| Timetable | Scheduling rule |
| Daylight saving time | Local clock offset change |

- Airflow 3 trigger timetables may use a zero-width interval, so do not assume a daily run covers the previous day
- Airflow 3 uses logical_date rather than the removed execution_date
- Use UTC for machine intervals and a named zone for local business days

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Schedule | EventBridge Scheduler | Cloud Scheduler |
| DAG timetable | MWAA | Managed Service for Apache Airflow |
| Time zone | Set per supported schedule | Set per supported schedule |

## Examples

**Python: calculate a business-day interval**

```python
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

zone = ZoneInfo("Europe/Lisbon")
start = datetime(2026, 3, 29, tzinfo=zone)
end = datetime(2026, 3, 30, tzinfo=zone)
elapsed = end.astimezone(ZoneInfo("UTC")) - start.astimezone(ZoneInfo("UTC"))
print(elapsed)
```

**Output:** 23:00:00, because clocks move forward that day

**Python: half-open daily intervals**

```python
from datetime import date, timedelta

def interval(day):
    return day, day + timedelta(days=1)

first, second = interval(date(2026, 1, 1)), interval(date(2026, 1, 2))
print(first[1] == second[0])
```

**Output:** True

**SQL: select the interval, not the current time**

```sql
CREATE TABLE orders (id INTEGER, ordered_at TEXT);
INSERT INTO orders VALUES (1, '2026-01-01 23:59:59'), (2, '2026-01-02 00:00:00');
SELECT id FROM orders WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-01-02';
```

**Result:** 1

**Python: find a repeated local hour**

```python
from datetime import datetime
from zoneinfo import ZoneInfo

zone = ZoneInfo("Europe/Lisbon")
first = datetime(2026, 10, 25, 1, 30, tzinfo=zone, fold=0)
second = datetime(2026, 10, 25, 1, 30, tzinfo=zone, fold=1)
print(first.utcoffset() != second.utcoffset())
```

**Output:** True. This local time occurs twice.

**Airflow: explicit data intervals**

```text
from airflow.sdk import CronDataIntervalTimetable, dag, task
from pendulum import datetime

@dag(
    start_date=datetime(2026, 1, 1, tz="Europe/Lisbon"),
    schedule=CronDataIntervalTimetable("0 2 * * *", timezone="Europe/Lisbon"),
    catchup=False,
)
def daily_orders():
    @task
    def load(data_interval_start=None, data_interval_end=None):
        print(data_interval_start, data_interval_end)

    load()

daily_orders()
```

This run covers 02:00 to 02:00. Choose boundaries that match the business definition.

## Common Pitfalls

- Calling now inside a rerun to choose data
- Assuming every day has 24 hours
- Confusing logical date with actual start time
- Assuming two Airflow timetables have the same interval

## Interview Questions

**1. Logical date or start time?**

Logical date labels the scheduled work. Start time records when it actually ran.

**2. Why use half-open intervals?**

Adjacent runs cover each instant once.

**3. How do you handle daylight saving time?**

Use named zones, test transitions and define local business intervals clearly.

## Links

- Batch Ingestion
- Date and String Functions
