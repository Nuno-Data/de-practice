# SQL Questions

## Overview

SQL is in almost every data engineering interview, usually as live coding on a shared editor or an online test. Interviewers check **correctness with tricky data** (NULLs, duplicates, ties, missing dates), **use of window functions and CTEs**, **readability**, and whether you can **explain performance**. Practice the recurring patterns until you can write them without thinking, then talk through edge cases out loud.

| Pattern | Typical question | Key tool |
|---|---|---|
| Top N per group | Top 3 products by revenue in each category | ROW_NUMBER, RANK, DENSE_RANK |
| Deduplication | Keep the latest record per customer | ROW_NUMBER over the key, ordered by timestamp |
| Running totals | Cumulative revenue per day | SUM OVER ORDER BY |
| Period over period | Month-over-month growth | LAG |
| Gaps and islands | Longest streak of consecutive login days | Date minus ROW_NUMBER |
| Retention and cohorts | Users active again 7 days after sign-up | Self-join or conditional aggregation |
| Anti-join | Customers with no orders | LEFT JOIN with IS NULL, or NOT EXISTS |
| Second highest | Second highest salary | DENSE_RANK, or MAX below MAX |
| Pivot | Revenue per month as columns | Conditional aggregation with CASE or FILTER |
| Median and percentiles | Median order value | PERCENTILE_CONT or MEDIAN |

**How to answer a SQL question**

- Restate the output: one row per what, which columns
- Ask about duplicates, NULLs, ties, time zones and what "active" means
- Build it step by step with CTEs, check each step, then combine
- Test with an edge case and mention indexes, partitions or performance at the end

## Questions

1. Find the top 2 products by revenue in each category, including ties.
1. Keep only the latest row per customer from a table with duplicates.
1. Calculate month-over-month revenue growth in percent.
1. Find each user's longest streak of consecutive active days.
1. Find customers who never placed an order.
1. What is the difference between WHERE and HAVING, and between RANK and DENSE_RANK?
1. Why does COUNT(column) differ from COUNT(*)?
1. How would you speed up a slow query on a 2 TB table?

## Answers

**Setup used by the answers below**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES (1, 'books', 'A', 100), (2, 'books', 'B', 300), (3, 'books', 'C', 300), (4, 'books', 'D', 50), (5, 'games', 'E', 500), (6, 'games', 'F', 200)) AS t(id, category, product, revenue);
CREATE TABLE logins AS SELECT * FROM (VALUES (1, DATE '2026-12-01'), (1, DATE '2026-12-02'), (1, DATE '2026-12-03'), (1, DATE '2026-12-05'), (2, DATE '2026-12-01'), (2, DATE '2026-12-03')) AS t(user_id, day);
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'Ana', '2026-12-01 09:00'), (1, 'Ana M', '2026-12-03 10:00'), (2, 'Ben', '2026-12-02 08:00'), (3, 'Cy', '2026-12-02 08:00')) AS t(id, name, updated_at);
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1, DATE '2026-10-05', 120.0), (11, 2, DATE '2026-11-07', 150.0), (12, 1, DATE '2026-11-20', 90.0), (13, 2, DATE '2026-12-01', 300.0)) AS t(order_id, customer_id, order_date, amount);
```

**1. Top 2 products per category, including ties.**

**Strong answer:** DENSE_RANK keeps ties and does not skip ranks; filter in an outer query because window functions cannot be used in WHERE.

```sql
SELECT category, product, revenue FROM (SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rk FROM sales) WHERE rk <= 2 ORDER BY category, revenue DESC, product;
```

**Result:** books B 300, books C 300, books A 100, games E 500, games F 200. B and C tie for first, so A is second. With ROW_NUMBER only two books rows would return; with RANK, A would be rank 3 and be dropped. Ask which one the business wants.

**2. Latest row per customer.**

**Strong answer:** Number rows per key by timestamp descending and keep row 1. Add a tie-breaker column so the result is deterministic.

```sql
SELECT id, name FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC, name) AS rn FROM customers) WHERE rn = 1 ORDER BY id;
```

**Result:** (1, Ana M), (2, Ben), (3, Cy). DuckDB, Snowflake and BigQuery also support QUALIFY rn = 1, which avoids the subquery.

**3. Month-over-month growth.**

**Strong answer:** Aggregate to months first, then LAG; guard against division by zero with NULLIF.

```sql
WITH m AS (SELECT date_trunc('month', order_date) AS month, sum(amount) AS revenue FROM orders GROUP BY 1) SELECT strftime(month, '%Y-%m') AS month, revenue, round(100 * (revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 1) AS growth_pct FROM m ORDER BY month;
```

**Result:** 2026-10 120 NULL, 2026-11 240 100.0, 2026-12 300 25.0. Mention that months with no orders are missing; join to a calendar table if they must appear as zero.

**4. Longest streak of consecutive days.**

**Strong answer:** Gaps and islands: within a streak, the date minus its row number is constant, so it identifies the island.

```sql
WITH g AS (SELECT user_id, day, day - CAST(ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS INTEGER) AS grp FROM (SELECT DISTINCT user_id, day FROM logins)) SELECT user_id, max(n) AS longest FROM (SELECT user_id, grp, count(*) AS n FROM g GROUP BY ALL) GROUP BY user_id ORDER BY user_id;
```

**Result:** (1, 3), (2, 1). The DISTINCT protects against several logins on the same day.

**5. Customers who never ordered.**

**Strong answer:** NOT EXISTS is clear and safe with NULLs; NOT IN returns nothing if the subquery contains a NULL.

```sql
SELECT DISTINCT c.id FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
```

**Result:** 3. Only Cy has no orders.

**6. WHERE versus HAVING, RANK versus DENSE_RANK.**

**Strong answer:** WHERE filters rows before grouping, HAVING filters groups after aggregation. With values 300, 300, 100, RANK gives 1, 1, 3 and DENSE_RANK gives 1, 1, 2; ROW_NUMBER gives 1, 2, 3 in an arbitrary order for the ties.

**7. COUNT(column) versus COUNT(*).**

**Strong answer:** COUNT(*) counts rows; COUNT(column) counts non-NULL values of that column; COUNT(DISTINCT column) counts distinct non-NULL values.

**8. Speeding up a query on a 2 TB table.**

**Strong answer:** Read the plan, make sure partition and cluster filters apply on raw columns, select only needed columns, filter and aggregate before joins, check join grain, avoid DISTINCT used to hide duplicates, and pre-aggregate for repeated dashboard queries.

**Follow-up: the interviewer says "now there are duplicate rows in sales".** Deduplicate first with ROW_NUMBER over the natural key in a CTE, then rank.

## Mistakes to Avoid

- Writing the whole query at once instead of building and checking CTEs
- Forgetting ties, NULLs and duplicates
- Using NOT IN with a nullable subquery
- Filtering on a window function in WHERE
- Integer division (in some engines 1 / 2 = 0): multiply by 100.0 or cast
- Not saying out loud what you are doing

## Practice Log

| Date | Problem | Pattern | Time | Mistake and fix |
|---|---|---|---|---|
| example | Top 2 per category | DENSE_RANK | 9 min | Used ROW_NUMBER first and lost a tie |

## Links

- Window Functions
- Common Patterns: Deduplication, Gaps and Islands, Running Totals
- Query Optimization Checklist
