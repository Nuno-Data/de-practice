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

## Links

- Filtering and Sorting
- Scheduling, Intervals and Time Zones
