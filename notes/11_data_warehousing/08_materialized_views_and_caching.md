# Materialized Views and Caching

## Summary

Materialization stores computed results. Caching reuses results or data already read. Both trade **storage and freshness for speed**.

## Key Concepts

| Option | Stores | Control |
|---|---|---|
| View | Query definition | Always computed |
| Materialized view | Results | Platform refresh rules |
| Summary table | Results | Pipeline controls refresh |
| Result cache | Previous query result | Platform rules |
| BI cache | Dashboard data | BI tool |

- Incremental refresh depends on query and platform limits
- Security and current data still matter when reusing results

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Materialized view | Redshift | BigQuery |
| In-memory BI acceleration | AWS Quick Sight in-memory engine | BigQuery BI Engine |
| Managed cache | ElastiCache | Memorystore |

## Examples

**SQL: create a summary table**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES
    (DATE '2026-01-01', 'Porto', 20), (DATE '2026-01-01', 'Lisbon', 30)
) AS t(day, city, amount);
CREATE TABLE daily_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
SELECT * FROM daily_summary;
```

**Result:** January 1 has 50.

**SQL: show staleness and refresh**

```sql
INSERT INTO sales VALUES (DATE '2026-01-01', 'Porto', 10);
SELECT (SELECT SUM(amount) FROM sales) AS source, (SELECT SUM(revenue) FROM daily_summary) AS summary;
CREATE OR REPLACE TABLE daily_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
SELECT (SELECT SUM(amount) FROM sales) = (SELECT SUM(revenue) FROM daily_summary) AS current;
```

**Result:** 60 and 50 before refresh, then true

**SQL: compare a live view**

```sql
CREATE VIEW live_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
INSERT INTO sales VALUES (DATE '2026-01-02', 'Porto', 5);
SELECT COUNT(*) FROM live_summary;
SELECT COUNT(*) FROM daily_summary;
```

**Result:** 2 in the live view, and 1 in the stored summary

**Python: cache with a data version**

```python
cache, calls = {}, 0

def revenue(city, version):
    global calls
    key = (city, version)
    if key not in cache:
        calls += 1
        cache[key] = 50 + version
    return cache[key]

print(revenue("Porto", 1), revenue("Porto", 1), revenue("Porto", 2), calls)
```

**Output:** 51 51 52 2

**BigQuery materialized view**

```text
CREATE MATERIALIZED VIEW analytics.daily_sales
OPTIONS (enable_refresh = TRUE) AS
SELECT order_date, SUM(total) AS revenue
FROM analytics.orders
GROUP BY order_date;
```

## Common Pitfalls

- Assuming results are always current
- Materializing rarely used queries
- Forgetting refresh and storage cost
- Caching sensitive data across access boundaries

## Interview Questions

**1. View or materialized view?**

A view runs its query. A materialized view stores results and has refresh rules.

**2. When use a summary table?**

When you need explicit control, tests and scheduled refresh.

**3. How do you define freshness?**

State the maximum acceptable age and measure it.

## Links

- Denormalization
- Models and Materializations
