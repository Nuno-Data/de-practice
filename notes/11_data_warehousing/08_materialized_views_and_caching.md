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

## Deep Dive

**The same trade everywhere**

Compute once and read many times, paying with storage, refresh and age. The decision is arithmetic. If a query costs 2 and runs 300 times a day, that is 600. A refresh every hour costs 24 x 2 = 48 and reading the result nearly nothing. If it runs 5 times a day, materializing costs more than it saves. Do this calculation before talking about tools.

**Five places where results are kept**

Local data cache: blocks on SSD near compute, lost when it stops. Result cache: an identical query on unchanged data returns the earlier answer, for about 24 hours in BigQuery and Snowflake. Materialized view: the platform maintains it. Summary table: your pipeline maintains it. BI extract: the tool holds a copy. Know which one answered before measuring performance. Disable the result cache in tests.

**Why the result cache misses**

Text must be essentially identical, underlying data unchanged, no non-deterministic function such as the current time, the same settings and permissions. A dashboard with CURRENT_TIMESTAMP() in the filter never hits. Replace it by a literal date and it may. This is a cheap improvement that impresses interviewers.

**Incremental maintenance**

Sums and counts can be updated with only new rows: old sum plus new rows. With deletes, subtract. MIN and MAX under deletes need a rescan, since the deleted row may have been the minimum. Distinct counts need sketches. Outer joins are difficult. Platforms therefore limit what they can refresh incrementally, and fall back to full refresh, sometimes without you noticing. Check the refresh mode after creation.

**Can the optimizer use it without being named?**

Some platforms rewrite a query on the base table to use a suitable materialized view. This is useful for BI tools that generate SQL. It works only when the query can be derived: daily sums can answer monthly sums, but not distinct users.

**Staleness has rules**

BigQuery can combine the stored result with new base rows, so answers are current, unless you allow a maximum staleness to save cost. Snowflake materialized views are kept current by a background service, and dynamic tables follow a target lag. Redshift refreshes automatically or manually, and may be behind. The word is the same and the promise is different. Always ask "how old may this be?" and show the data time on the dashboard.

**Summary tables give control**

They have tests, order, backfill, names, and any SQL. They are the default in dbt-style work. Choose platform materialized views for simple aggregations with many readers and no desire for a pipeline. Choose summary tables when logic is complex or tested publication matters.

**Invalidation**

With a cache keyed by question and data version, old answers simply stop being asked for. With a time limit, you accept a maximum age. Deleting keys by event is precise and easily forgotten in one path. Prefer versions, then time limits.

**Security trap**

A cached or materialized result may contain data from a user who could see more. If row rules depend on the user, the cache key must include the user or the rule must be applied after. A BI extract run by an administrator and shown to everybody is a classic leak.

**A caching problem that hides a modeling problem**

If every dashboard needs caching to be usable, look at grain and layout first. A correct daily table with 4 million rows does not need a cache in front of 6 billion events.

**When does it pay?**

```python
def daily_cost(query_cost, reads, refreshes, read_cost=0.01):
    return query_cost * reads, round(query_cost * refreshes + read_cost * reads, 2)

print(daily_cost(2, 300, 24), daily_cost(2, 5, 24))
```

**Output:** (600, 51.0) (10, 48.05). Materialize the first, not the second.

**Incremental sum, and why MIN is different**

```python
rows, total, low = [10, 4, 7], 21, 4
removed = 4
rows.remove(removed)
total -= removed
print(total == sum(rows), low == min(rows), min(rows))
```

**Output:** True False 7. The sum can be adjusted, the minimum needs a rescan.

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

## Interview Answers in Depth

**When do you materialize?**

**Strong answer:** When reads times cost is clearly larger than refreshes times cost, users accept a defined age, and the logic is shared. I compare the numbers, choose a platform view for simple aggregates or a tested table for complex logic, show the data time, and review usage later.

**Follow-up: and before that?** I check columns read, pruning, grain and repeated queries, because the base table may be the issue.

**A dashboard is fast for the first user and slow afterwards, or the opposite. Why?**

**Strong answer:** First slow then fast suggests result or data cache, or compute resuming. Slow later suggests concurrency, changed data that invalidates the cache, or a different filter. I look at the query history for cache use, queue time and bytes.

**How do you avoid showing wrong cached data?**

**Strong answer:** Version in the key, a time limit, access context in the key, refresh after the tested publication, and monitoring of age.

**Trap:** "we refresh often" without measuring staleness.

## Links

- Denormalization
- Models and Materializations
