# Common Patterns: Deduplication, Gaps and Islands, Running Totals

## Summary

Many data engineering problems use a small set of SQL patterns. Learn the **shape of the problem**, then adapt the query to its grain and rules.

## Key Concepts

| Pattern | Main tool |
|---|---|
| Latest row | ROW_NUMBER |
| Top N per group | Ranking window |
| Running total | SUM OVER |
| Missing rows | Calendar and left join |
| Consecutive rows | Row-number difference |
| Sessions | LAG and running SUM |
| Pivot | Conditional aggregation |

## Deep Dive

**Patterns are questions in disguise**

Interviewers rarely say gaps and islands. They ask for the longest login streak, periods of continuous employment, or machines that were down for more than an hour. The skill is recognizing the shape. Train yourself to translate a story into one of a few forms: pick a row per group, compare with a neighbor, find consecutive runs, accumulate, or fill what is missing.

| Story contains | Shape |
|---|---|
| latest, first, most recent | One row per group |
| compared with yesterday | Neighbor, with LAG |
| consecutive, streak, continuous | Islands |
| missing, gaps | LEAD difference or calendar |
| so far, cumulative, balance | Running total |
| visit, session, inactivity | Sessions |
| overlapping periods | Merge intervals |

**Deduplication: first define duplicate**

Are two rows duplicates because all columns are equal, because they share a business key, or because they describe the same real event with different IDs? Each needs a different solution. Exact copies can use DISTINCT. A shared key needs a rule for the survivor and a deterministic tie-breaker. The third is entity matching, which is uncertain and needs thresholds and review. Keep the rejected rows somewhere, so you can explain what was removed.

**Why the islands trick works**

Number the rows of one user by date: 1, 2, 3. If the dates are consecutive, date and number increase together, so their difference stays constant. When a day is skipped, the date jumps but the number does not, so the difference changes. That constant difference is a label for the run. Group by it and you have the islands. It is worth being able to explain this in one sentence, because interviewers ask why it works.

Remove duplicate days first. Two logins on one day would increase the number but not the date, and would split a run that is really continuous.

**The other general method: flag and sum**

Mark each row that starts a new group with 1, others with 0, and take a running sum of the marks. The sum is a group number. This works for islands, sessions, status changes and merged intervals, because you can put any rule into the flag. If you remember only one technique, remember this one.

**Sessions**

A session starts when there is no previous event, or when the gap exceeds a limit. The usual 30 minutes is a convention, not a truth, so ask. In a batch job, a session that crosses midnight is cut if you process one day at a time. Read some hours before the day, and publish only sessions that can no longer change.

**Merging overlapping intervals**

Sort by start. A new group begins when the start is later than the largest end seen so far, not merely later than the previous row's end. A long interval can contain several short ones, and comparing only with the previous row fails in that case. Decide whether touching intervals count as one.

**Running totals in production**

Recomputing a running total over all history every day is simple and correct, but grows forever. Starting from yesterday's balance is fast, but one late transaction makes every later day wrong. A common compromise is to store monthly opening balances and recompute within the month, plus a controlled rebuild for older corrections.

**Retention and cohorts**

Assign each user a cohort, such as the month of their first purchase, compute the number of months since then for each activity, and count distinct users. Divide by the cohort size. Recent cohorts have not had time to reach later months, so their zeros mean not yet, not lost. Showing them as zero is a classic mistake.

**Longest streak, with the duplicate day handled**

```sql
CREATE TABLE logins AS SELECT * FROM (VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-01'), (1, DATE '2026-01-02'), (1, DATE '2026-01-03'), (1, DATE '2026-01-05')) AS t(user_id, day);

WITH days AS (SELECT DISTINCT user_id, day FROM logins),
marked AS (SELECT *, CASE WHEN day - LAG(day) OVER (PARTITION BY user_id ORDER BY day) = 1 THEN 0 ELSE 1 END AS starts FROM days),
grouped AS (SELECT *, SUM(starts) OVER (PARTITION BY user_id ORDER BY day ROWS UNBOUNDED PRECEDING) AS streak FROM marked)
SELECT user_id, MIN(day) AS first_day, COUNT(*) AS days FROM grouped GROUP BY user_id, streak ORDER BY days DESC LIMIT 1;
```

**Result:** user 1 has a 3-day streak from January 1.

## AWS and GCP

**Latest row in Redshift or BigQuery:**

```text
SELECT id, city, updated_at
FROM raw_users
WHERE id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC, city) = 1;
```

## Examples

**Keep the latest row**

```sql
CREATE TABLE raw_users (id INTEGER, city TEXT, updated_at TEXT);
INSERT INTO raw_users VALUES (1, 'Porto', '2026-01-01'), (1, 'Lisbon', '2026-02-01'), (2, 'Faro', '2026-01-01');
SELECT id, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) AS rn FROM raw_users
) AS x WHERE rn = 1 ORDER BY id;
```

**Result:** 1 Lisbon, 2 Faro

**Find numeric gaps**

```sql
CREATE TABLE invoices (id INTEGER);
INSERT INTO invoices VALUES (1), (2), (5), (6), (9);
SELECT id + 1 AS gap_start, next_id - 1 AS gap_end
FROM (SELECT id, LEAD(id) OVER (ORDER BY id) AS next_id FROM invoices) AS x
WHERE next_id - id > 1 ORDER BY id;
```

**Result:** 3 to 4, 7 to 8

**Find consecutive islands**

```sql
WITH numbered AS (
    SELECT id, id - ROW_NUMBER() OVER (ORDER BY id) AS island FROM invoices
)
SELECT MIN(id) AS island_start, MAX(id) AS island_end
FROM numbered GROUP BY island ORDER BY island_start;
```

**Result:** 1 to 2, 5 to 6, 9 to 9

**Find login streaks (SQLite)**

```sql
CREATE TABLE logins (user_id INTEGER, day TEXT);
INSERT INTO logins VALUES (1, '2026-01-01'), (1, '2026-01-02'), (1, '2026-01-04');
WITH marked AS (
    SELECT user_id, day,
        JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS island
    FROM (SELECT DISTINCT user_id, day FROM logins) AS x
)
SELECT user_id, MIN(day), MAX(day), COUNT(*) AS days
FROM marked GROUP BY user_id, island ORDER BY MIN(day);
```

**Result:** a 2-day streak and a 1-day streak

**Running total and share**

```sql
CREATE TABLE sales (day TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-01', 20), ('2026-01-02', 30), ('2026-01-03', 50);
SELECT day,
    SUM(amount) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) AS running_total,
    100.0 * amount / SUM(amount) OVER () AS pct
FROM sales ORDER BY day;
```

**Result:** running totals 20, 50, 100 and shares 20, 30, 50

**Build sessions with a 30-minute gap (SQLite)**

```sql
CREATE TABLE clicks (user_id INTEGER, clicked_at TEXT);
INSERT INTO clicks VALUES
    (1, '2026-01-01 10:00:00'), (1, '2026-01-01 10:10:00'), (1, '2026-01-01 11:00:00');
WITH marked AS (
    SELECT *, CASE
        WHEN STRFTIME('%s', clicked_at) - STRFTIME('%s', LAG(clicked_at) OVER (
            PARTITION BY user_id ORDER BY clicked_at
        )) <= 1800 THEN 0 ELSE 1 END AS starts_session
    FROM clicks
)
SELECT clicked_at, SUM(starts_session) OVER (
    PARTITION BY user_id ORDER BY clicked_at ROWS UNBOUNDED PRECEDING
) AS session_number
FROM marked ORDER BY clicked_at;
```

**Result:** sessions 1, 1, 2

**Pivot status counts**

```sql
CREATE TABLE orders (city TEXT, status TEXT);
INSERT INTO orders VALUES ('Porto', 'paid'), ('Porto', 'new'), ('Lisbon', 'paid');
SELECT city,
    SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid,
    SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_orders
FROM orders GROUP BY city ORDER BY city;
```

**Result:** Lisbon 1 and 0, Porto 1 and 1

**Merge overlapping date ranges**

```sql
CREATE TABLE ranges (start_day TEXT, end_day TEXT);
INSERT INTO ranges VALUES ('2026-01-01', '2026-01-05'), ('2026-01-04', '2026-01-08'), ('2026-01-10', '2026-01-12');
WITH marked AS (
    SELECT *, CASE WHEN start_day <= MAX(end_day) OVER (
        ORDER BY start_day, end_day ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
    ) THEN 0 ELSE 1 END AS starts_group
    FROM ranges
), grouped AS (
    SELECT *, SUM(starts_group) OVER (
        ORDER BY start_day, end_day ROWS UNBOUNDED PRECEDING
    ) AS group_id FROM marked
)
SELECT MIN(start_day), MAX(end_day) FROM grouped GROUP BY group_id ORDER BY group_id;
```

**Result:** January 1 to 8, and January 10 to 12

## Common Pitfalls

- Deduplicating without a deterministic tie-breaker
- Forgetting to remove duplicate days before finding streaks
- Choosing a session gap without a business rule
- Ignoring whether range ends are inclusive

## Interview Questions

**1. How do you keep the latest row per key?**

Number rows by key and latest timestamp with a tie-breaker, then keep the first.

**2. How does gaps and islands work?**

Consecutive values keep the same difference from their row number.

**3. How do you build sessions?**

Flag large gaps with LAG, then calculate a running sum of the flags.

## Interview Answers in Depth

**Find users who logged in on at least three consecutive days.**

**Strong answer:** I first reduce to distinct user and day. Then I flag a row when the previous day is not exactly one day earlier, take a running sum of the flags to number the streaks, group by user and streak, and keep counts of three or more. The row-number difference method also works, because date minus row number is constant within a run.

**Follow-up: what if time zones matter?** I define the business day first, then derive the date in that zone.

**Trap:** forgetting duplicate logins on one day.

**Deduplicate a table that receives the same event several times.**

**Strong answer:** I clarify what makes an event the same, ideally an event ID. I keep one row per ID with ROW_NUMBER, ordered by version or ingestion time plus a tie-breaker. If copies conflict, I do not choose silently: I apply an agreed rule or quarantine them. For pipelines I also enforce uniqueness on write, so duplicates do not return.

**How would you sessionize clickstream data?**

**Strong answer:** Per user, order by event time, flag a new session when the gap exceeds the agreed inactivity limit or there is no previous event, and take a running sum. I handle sessions that cross batch boundaries with a look-back, and late events by recomputing the affected users.

**Merge overlapping bookings into continuous periods.**

**Strong answer:** Order by start, keep the maximum end seen so far with a window over the preceding rows, and flag a new group when the current start is greater than that maximum. A running sum numbers the groups, then I take MIN of start and MAX of end. I ask whether periods that touch should merge.

**Trap:** comparing only with the previous row's end.

## Links

- Window Functions
- SQL Questions
