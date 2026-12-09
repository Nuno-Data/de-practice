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

## Deep Dive

**Three times that people mix up**

When the run starts, which data it covers, and when it was created in the scheduler. A run that starts on 2 January at 03:00 may cover 1 January. If someone reruns it in March, it starts in March and still must cover 1 January. Everything that follows from this is one rule: the data range comes from the run's parameters, never from the current clock.

**Half-open intervals**

Use start <= time < end. Then consecutive intervals touch without overlap or gap. Using BETWEEN with 23:59:59 loses events in the last second, and including both ends counts midnight twice. It is a small detail that shows experience.

**The schedule is a promise about completeness**

Starting at 00:05 for yesterday's data assumes that the source is complete at 00:05. If late data arrives up to 02:00, you either start later, wait for a signal, or process again. Measure the arrival times before deciding. The earliest possible start is not automatically the best one.

**Cron, its traps**

In cron, day of month and day of week together usually mean "or", not "and". A job at */7 minutes restarts at each hour, so the gap at the end is 4 minutes. Month ends need special care. And if a run takes longer than the interval, the next one may overlap: limit to one active run, or make the overlap safe.

**Daylight saving time**

In a zone with summer time, one day a year has 23 hours and one has 25. The local time 01:30 may not exist or may occur twice. A job scheduled at that time may be skipped or run twice, depending on the scheduler. Calculations that add 24 hours land on the wrong local time. Keep machines in UTC, and convert to the business zone to define the business day. For an hourly job over a local day, expect 23, 24 or 25 partitions.

**Business days**

Finance calendars have holidays, month ends and closing days that cron cannot express. Put the calendar in a table, have a daily run check it, and skip with an explicit state. Custom timetables can do the same.

**Airflow specifics worth knowing**

Historically a daily run was started after its interval ended, so the date label was the previous day. It confused everyone. Airflow 3 changed defaults and names: logical_date replaced execution_date, and with trigger-style timetables the interval can have zero width. Older DAGs with data intervals remain. So state which timetable you use, and read the interval explicitly. In an interview, explain the idea and mention that versions differ.

**Thundering herd**

If 300 DAGs start at 00:00, the scheduler, the database and the warehouse have a peak and then nothing. Distribute start times, give priorities, and limit with pools. It is the cheapest improvement in many platforms.

**Late runs and catching up**

After an outage, should all missed intervals run, only the latest, or one large one? For a snapshot, only the latest matters. For incremental facts, all do. Choose per pipeline, limit parallel runs, and protect the source.

**Two calendars in one query**

Users in Lisbon and a server in UTC disagree on the day of an event at 23:30 in summer. Define the reporting zone, keep the original instant, and store the local date as a column.

**A day with 23 hours and one with 25**

```python
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

def day_hours(day, zone="Europe/Lisbon"):
    z = ZoneInfo(zone)
    start = datetime(day.year, day.month, day.day, tzinfo=z).astimezone(timezone.utc)
    nxt = day + timedelta(days=1)
    end = datetime(nxt.year, nxt.month, nxt.day, tzinfo=z).astimezone(timezone.utc)
    return (end - start).total_seconds() / 3600

print([day_hours(d) for d in (date(2026, 3, 29), date(2026, 6, 1), date(2026, 10, 25))])
```

**Output:** [23.0, 24.0, 25.0]

**The last second, and midnight**

```sql
WITH e(t) AS (VALUES (TIMESTAMP '2026-01-01 00:00:00'), (TIMESTAMP '2026-01-01 23:59:59.500'), (TIMESTAMP '2026-01-02 00:00:00'))
SELECT COUNT(*) FILTER (t >= '2026-01-01' AND t < '2026-01-02') AS half_open,
       COUNT(*) FILTER (t BETWEEN '2026-01-01' AND '2026-01-01 23:59:59') AS last_second_lost,
       COUNT(*) FILTER (t BETWEEN '2026-01-01' AND '2026-01-02') AS midnight_included
FROM e;
```

**Result:** 2, 1 and 3. Only the half-open interval is right.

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

## Interview Answers in Depth

**What is the difference between logical date and start time?**

**Strong answer:** The logical date labels the run and, depending on the timetable, defines the data interval. The start time is when the process really began. A rerun has the same logical date and a new start time. So queries use the interval. In Airflow the exact relation depends on version and timetable.

**Trap:** using datetime.now() to select data.

**How do you schedule a job for local business days?**

**Strong answer:** I define the business zone, calculate the day's boundaries in that zone and convert to UTC, handle 23- and 25-hour days, avoid the ambiguous hour, and use a calendar for holidays. I test the two change dates.

**A daily job sometimes takes 26 hours. What happens?**

**Strong answer:** Runs overlap. They may write the same target, compete for resources and grow the delay. I limit to one active run, make it idempotent, and fix capacity or split the work. If it can never catch up, the design must change.

**Follow-up: why not simply skip?** For incremental data a skipped interval is lost unless the next run covers it.

## Links

- Batch Ingestion
- Date and String Functions
