# Freshness, Volume and Completeness Checks

## Summary

These three checks catch most production problems: **data is late, too much or too little arrived, or fields are empty**. They are cheap, generic and should exist on every important table.

## Key Concepts

| Check | Measures | Typical rule |
|---|---|---|
| Freshness | Age of newest data | max(loaded_at) within 2 hours |
| Volume | Rows per period | Within range of recent days |
| Completeness | Nulls or missing partitions | Null share below 1 percent |

- Use event time and load time: they answer different questions
- Compare volume with the same weekday, because of weekly patterns
- An empty table passes many tests: always check volume

## Deep Dive

**Why these three first**

They need no business knowledge, work on any table, and catch the most frequent failures: a job did not run, a source stopped, a file was half written, a filter dropped data. A platform team can deploy them to hundreds of tables in a day from metadata. Then owners add specific rules. In interviews, naming these as the first layer shows practical experience.

**Freshness: what timestamp?**

Load time (when your pipeline wrote) tells whether the pipeline runs. Event time (when the business event happened) tells whether the data is current. If the source system stops creating events but your pipeline keeps running, load time looks fresh while the data is old. Monitor both for important tables. For tables without timestamps, use table metadata: last modified time from the warehouse information schema or table format history.

**Freshness thresholds**

Derive from the schedule and the requirement. A job running hourly that takes 20 minutes: alert at about 90 minutes, not 61. A daily file usually arriving at 3:00 with a deadline at 7:00: warn at 5:00, error at 6:30, so there is time to act. Use the service level agreed with users, minus time needed to fix.

**Volume: absolute and relative**

Absolute rules: never zero, never above a physical maximum. Relative rules: compared with history. Use the same weekday, because Mondays differ from Sundays, and consider month ends, holidays and campaigns. Ratios are useful too: rows in orders divided by sessions, or rows per store. A store missing in an otherwise normal total hides in the total but not in rows per store.

**Volume in streaming**

Count events per minute and compare with the same minute last week. Silence is a signal: zero events for five minutes from a source that never stops is an incident. Watch consumer lag together with volume.

**Completeness**

Column level: null rate and placeholder rate. Segment level: every expected store, country or source present. Time level: every expected partition present. Use a calendar or list of expected values joined with what arrived, as the base example shows. Completeness of a period should be checked after late data had time to arrive: yesterday's data is not complete at 00:01.

**Late data and closing a period**

Data for a day keeps arriving for hours or days. Decide when a period is closed and checked as final: for example after 48 hours. Before that, publish with a label "preliminary" or check against lower thresholds. Users of finance data must know which numbers can still change.

**Where to run the checks**

After each load, as part of the pipeline, so failures stop downstream steps. And independently on a schedule, because a pipeline that never runs never runs its checks either. The independent check is what catches the job that silently stopped. dbt source freshness, Airflow sensors with timeouts, warehouse scheduled queries and observability tools all do this.

**Alert fatigue**

A freshness alert on 500 tables when one upstream job fails gives 500 alerts. Group by root asset with lineage, alert the owner of the first failing asset, and suppress children. Send warnings to a channel and only errors to on-call.

**Expected arrivals with a calendar**

```sql
CREATE TABLE expected AS SELECT s.store, CAST(d AS DATE) AS day FROM (VALUES ('S1'), ('S2'), ('S3')) AS s(store), generate_series(DATE '2026-12-01', DATE '2026-12-02', INTERVAL 1 DAY) AS g(d);
CREATE TABLE arrived AS SELECT * FROM (VALUES ('S1', DATE '2026-12-01'), ('S2', DATE '2026-12-01'), ('S3', DATE '2026-12-01'), ('S1', DATE '2026-12-02'), ('S3', DATE '2026-12-02')) AS t(store, day);
SELECT e.store, e.day FROM expected e LEFT JOIN arrived a USING (store, day) WHERE a.store IS NULL;
```

**Result:** S2 on 2026-12-02. The day's total would only be a third lower than usual.

**Load time fresh, event time stale**

```python
from datetime import datetime as dt

now = dt(2026, 12, 4, 9, 0)
last_load, last_event = dt(2026, 12, 4, 8, 55), dt(2026, 12, 3, 14, 0)
print((now - last_load).seconds // 60, round((now - last_event).total_seconds() / 3600, 1))
```

**Output:** 5 19.0. The pipeline ran 5 minutes ago, but the newest event is 19 hours old.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Freshness | Glue Data Quality DataFreshness rule | Knowledge Catalog freshness checks |
| Volume | Glue Data Quality RowCount rule | Row count rules, BigQuery queries |
| Alerts | CloudWatch | Cloud Monitoring |

## Examples

**SQL: freshness**

```sql
CREATE TABLE events AS SELECT * FROM (VALUES (TIMESTAMP '2026-12-04 05:10'), (TIMESTAMP '2026-12-04 06:40')) AS t(loaded_at);
SELECT date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-12-04 09:00') AS age_min, date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-12-04 09:00') > 120 AS stale FROM events;
```

**Result:** age 140 minutes, stale true

**SQL: volume compared with history**

```sql
CREATE TABLE daily AS SELECT * FROM (VALUES ('2026-11-27', 1000), ('2026-11-28', 980), ('2026-11-29', 1020), ('2026-11-30', 990), ('2026-12-01', 1010), ('2026-12-02', 1005), ('2026-12-03', 410)) AS t(day, n);
SELECT n, (SELECT AVG(n) FROM daily WHERE day < '2026-12-03') AS avg_before, n < 0.5 * (SELECT AVG(n) FROM daily WHERE day < '2026-12-03') AS alert FROM daily WHERE day = '2026-12-03';
```

**Result:** 410 rows, average before 1000.83, alert true

**SQL: missing partitions**

```sql
CREATE TABLE loaded AS SELECT * FROM (VALUES (DATE '2026-12-01'), (DATE '2026-12-02'), (DATE '2026-12-04')) AS t(day);
SELECT CAST(d AS DATE) AS missing FROM generate_series(DATE '2026-12-01', DATE '2026-12-04', INTERVAL 1 DAY) AS g(d) WHERE CAST(d AS DATE) NOT IN (SELECT day FROM loaded);
```

**Result:** 2026-12-03

## Common Pitfalls

- Freshness from load time when the source stopped sending new events
- Fixed volume limits on growing data
- Ignoring weekends and holidays
- No check for empty partitions

## Interview Questions

**1. Which checks would you add first?**

Freshness, volume and completeness on every important table, plus unique keys.

**2. Event time or load time freshness?**

Load time shows the pipeline runs. Event time shows the source is still sending current data.

**3. How do you set volume limits?**

From history, by weekday, with a margin, and reviewed as data grows.

## Interview Answers in Depth

**A dashboard showed yesterday's numbers as final but they were incomplete. How do you prevent this?**

**Strong answer:** Completeness check against expected sources per day, freshness on event time, a defined closing time for each period, and a label on the dashboard for preliminary data. The publish step waits for the completeness check.

**Follow-up: what if one store is always late?** A separate threshold or window for that store, agreed with the business.

**How do you detect a pipeline that silently stopped?**

**Strong answer:** A freshness check that runs independently of the pipeline, on a schedule, with an alert when age passes the threshold.

**Trap:** only putting checks inside the pipeline.

**How do you set volume thresholds?**

**Strong answer:** From history by weekday or hour, as a percentage band, plus hard limits for zero, reviewed regularly. Segment counts for important dimensions.

## Links

- Monitoring, Alerting and SLAs
- Sources and Freshness
