# Date and String Functions

## Summary

Date and string functions prepare values for analysis, but their names **vary between databases**. Keep types, time zones and formats explicit.

## Key Concepts

| Task | PostgreSQL | BigQuery | SQLite |
|---|---|---|---|
| Month start | DATE_TRUNC('month', d) | DATE_TRUNC(d, MONTH) | DATE(d, 'start of month') |
| Add a day | d + INTERVAL '1 day' | DATE_ADD(d, INTERVAL 1 DAY) | DATE(d, '+1 day') |
| Extract year | EXTRACT(YEAR FROM d) | EXTRACT(YEAR FROM d) | STRFTIME('%Y', d) |
| Regex replace | REGEXP_REPLACE | REGEXP_REPLACE | Extension or application |

- Store instants in UTC when appropriate, and keep a named local zone if business rules need it
- A date has no time, while a timestamp represents a date and time with database-specific zone behavior

## Deep Dive

**Time is the hardest simple data type**

A moment in time, a calendar date and a wall-clock reading are three different things. An instant is the same everywhere: a payment happened at one moment. A date belongs to a place: that payment may be January 31 in New York and February 1 in Lisbon. A wall-clock time without a zone is ambiguous, and in autumn one local hour happens twice. Most date bugs come from storing one of these and treating it as another.

**A safe policy**

1. Store instants with a time zone, usually as UTC
1. Keep the original local zone when the business needs it
1. Convert to the business zone once, in a defined place
1. Derive the business date there, and store it
1. Group by the business date, not by a converted timestamp in each report

If five dashboards convert time zones themselves, they will disagree at midnight and during clock changes.

**Names that mislead**

In PostgreSQL, timestamp with time zone does not remember the zone you wrote. It converts to UTC for storage and displays it in the session zone. In BigQuery, TIMESTAMP is an instant and DATETIME has no zone. In other systems the names differ again. Never assume from the name: check what is stored and what the session setting does.

**Durations are not all the same length**

A day is usually 24 hours, but 23 or 25 at clock changes. A month has 28 to 31 days. Adding one month to January 31 needs a rule: most databases clamp to the last day of February, and then adding another month does not return to the 31st. So adding months is not reversible. For contracts and subscriptions, ask the business for the rule and test the end of months.

**Ages and differences**

Many DATEDIFF functions count boundaries crossed, not elapsed time. DATEDIFF of years between December 31 and January 1 is 1 in some databases, although one day passed. To compute an age, compare the birthday within the year. Read the definition before you trust a difference.

**Weeks and fiscal calendars**

ISO weeks start on Monday, and the first week of a year can begin in December. US calendars often start on Sunday. Fiscal years vary. Do not scatter this logic in queries. Build one calendar table with date, ISO week, fiscal period, holiday and weekday columns, and join to it. It also solves missing days.

**Text is more complex than it looks**

A character on screen may be several code points or bytes. LENGTH may count characters or bytes. Two strings that look identical can be different sequences, for example an accented letter stored as one code point or as two. Uppercasing is language dependent. Leading and trailing spaces, non-breaking spaces and invisible characters break joins. Normalizing text before comparing is essential, but do it in one shared place, and keep the original value for audit.

**Identifiers are not numbers**

Postal codes, phone numbers and account numbers may start with zero and may contain letters. Storing them as integers destroys information. You will never add two postal codes, which is a good test for whether something should be a number.

**Regular expressions**

They are powerful for extraction and dangerous for validation. A regex can show that something looks like an email, never that it exists. Complex patterns can also be very slow on unexpected input. Keep them simple, test them with bad examples, and prefer a parser for structured formats such as JSON, URLs or CSV.

**Month arithmetic is not reversible**

```sql
SELECT DATE '2026-01-31' + INTERVAL 1 MONTH AS plus_one,
       DATE '2026-01-31' + INTERVAL 1 MONTH - INTERVAL 1 MONTH AS back_again;

SELECT date_diff('year', DATE '2025-12-31', DATE '2026-01-01') AS boundaries_crossed;
```

**Result:** February 28, then January 28 rather than 31. The year difference is 1 although only one day passed.

## AWS and GCP

| Task | AWS Redshift | GCP BigQuery |
|---|---|---|
| Month start | DATE_TRUNC('month', d) | DATE_TRUNC(d, MONTH) |
| Add a day | DATEADD(day, 1, d) | DATE_ADD(d, INTERVAL 1 DAY) |
| Days between | DATEDIFF(day, a, b) | DATE_DIFF(b, a, DAY) |
| Combine text | LISTAGG(x, ',') | STRING_AGG(x, ',') |

## Examples

**Dates in SQLite**

```sql
SELECT DATE('2026-01-31', '+1 day') AS next_day,
       DATE('2026-02-18', 'start of month') AS month_start,
       CAST(JULIANDAY('2026-03-01') - JULIANDAY('2026-02-01') AS INTEGER) AS days;
```

**Result:** 2026-02-01, 2026-02-01, 28

**Aggregate by month (SQLite)**

```sql
CREATE TABLE sales (sold_at TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-05', 10), ('2026-01-20', 20), ('2026-02-01', 5);
SELECT STRFTIME('%Y-%m', sold_at) AS month, SUM(amount)
FROM sales GROUP BY month ORDER BY month;
```

**Result:** 2026-01 is 30, and 2026-02 is 5.

**The same in PostgreSQL**

```text
SELECT DATE_TRUNC('month', sold_at) AS month, SUM(amount)
FROM sales
GROUP BY DATE_TRUNC('month', sold_at)
ORDER BY month;
```

**The same in BigQuery for a DATE column**

```text
SELECT DATE_TRUNC(sold_date, MONTH) AS month, SUM(amount)
FROM sales
GROUP BY month
ORDER BY month;
```

**Clean text**

```sql
SELECT LOWER(TRIM('  Ana@Example.COM ')) AS email,
       REPLACE('AB-123', '-', '') AS code,
       SUBSTR('2026-INV', 1, 4) AS year;
```

**Result:** ana@example.com, AB123, 2026

**Split an email (SQLite)**

```sql
SELECT SUBSTR(email, 1, INSTR(email, '@') - 1) AS local_part,
       SUBSTR(email, INSTR(email, '@') + 1) AS domain
FROM (SELECT 'ana@example.com' AS email) AS x;
```

**Result:** ana and example.com

**Combine values in a chosen order (SQLite)**

```sql
SELECT GROUP_CONCAT(name, ', ' ORDER BY name)
FROM (SELECT 'Rui' AS name UNION ALL SELECT 'Ana') AS x;
```

**Result:** Ana, Rui

## Common Pitfalls

- Comparing timestamps with inconsistent zones
- Parsing ambiguous dates such as 01/02/2026
- Assuming every day has 24 hours in a local zone
- Cleaning identifiers in a way that merges distinct values

## Interview Questions

**1. How do you group timestamps by month?**

Truncate in the required time zone, then group.

**2. Why use half-open date ranges?**

They work without guessing the last possible timestamp.

**3. Why can string cleaning be risky?**

It can change meaning or create false duplicates.

## Interview Answers in Depth

**How do you handle time zones in a data platform?**

**Strong answer:** I store instants in UTC with a proper type, keep the local zone if the business needs local meaning, and convert to the business zone in one defined layer, where I also derive the business date. Reports group by that date. I test daylight saving changes and month ends, and I use half-open ranges for loads.

**Follow-up: what happens on the day clocks change?** The local day has 23 or 25 hours, and in autumn one local hour repeats, so local timestamps alone are ambiguous.

**Trap:** saying store everything in UTC and stopping there. Daily reports still need a business zone.

**Daily revenue differs between two dashboards. What do you check?**

**Strong answer:** First the date definition: which timestamp, such as ordered, paid or loaded, and which zone. Then filters, status rules, late data and refresh times. I compare one day record by record, find the difference, and move the definition into a shared model.

**Why use a calendar table?**

**Strong answer:** It gives one definition of weeks, fiscal periods and holidays, fills missing days, and makes queries simple joins instead of repeated date logic.

## Links

- Filtering and Sorting
- Scheduling, Intervals and Time Zones
