# Query Optimization Checklist

## Summary

Most slow queries **read too much data**, **join badly** or **sort and shuffle too much**. Read the plan, then work through a checklist: filter early, select only needed columns, prune partitions, join on good keys in the right order, aggregate before joining, and avoid functions on filtered columns.

## Key Concepts

| Check | Why it helps |
|---|---|
| Select only needed columns | Columnar engines read less data |
| Filter on partition and cluster columns | Skips whole files or blocks |
| Do not wrap filtered columns in functions | Lets the engine prune and use indexes |
| Aggregate or filter before joining | Fewer rows shuffled into the join |
| Join on keys with matching types | Avoids casts and bad estimates |
| Check join cardinality | Duplicated keys multiply rows |
| Use EXISTS or semi-joins for existence checks | Stops at the first match, no duplicates |
| Prefer UNION ALL over UNION | UNION removes duplicates with an extra sort or hash |
| Use window functions instead of self-joins | One pass instead of two |
| Approximate counts when exact is not needed | APPROX_COUNT_DISTINCT is much cheaper |
| Materialize repeated heavy logic | Pre-aggregated tables or materialized views |

**Reading a plan**

- Find the operators with the most rows or time
- Compare estimated and actual rows: big gaps mean stale statistics
- Look for full scans, cross joins, large sorts and spills

## Deep Dive

**Think in bytes and rows**

Query cost in analytical engines depends mostly on how many bytes are read from storage and how many rows move between operators, especially through shuffles, joins and sorts. Every checklist item reduces one of those. When you read a query, ask for each step: how much comes in, how much goes out, and could less come in?

**Read the plan before changing anything**

EXPLAIN shows the planned operators; EXPLAIN ANALYZE or the query profile shows actual rows and time. Look for full table scans where you expected pruning, joins whose output is larger than their inputs, large sorts and hash aggregates that spill, and estimates far from actual counts. Big estimate gaps mean stale or missing statistics, which lead to bad join orders and wrong broadcast decisions.

**Pruning needs simple predicates**

Partition pruning, zone maps, min and max statistics and indexes work on the raw column value. A predicate such as DATE(ts) = '2026-12-01', CAST(id AS STRING) = '42' or col + 1 > 10 may force the engine to compute the expression for every row. Rewrite as ranges on the raw column: ts >= '2026-12-01' AND ts < '2026-12-02'. Some engines can derive pruning through simple functions, but do not rely on it.

**Joins: cardinality first**

Before optimizing a join, confirm the grain of each side. Joining orders to a table that has two rows per customer silently doubles revenue and the cost. Use the uniqueness tests you would write in dbt. Reduce each side before the join: filter, select only needed columns, aggregate to the join grain. For existence checks use EXISTS or semi-joins instead of JOIN plus DISTINCT.

**Avoid repeated work**

Correlated subqueries that run per row, the same CTE referenced several times in engines that do not cache it, self-joins that a window function can replace, and UNION where UNION ALL is correct all repeat work. For a heavy calculation that many dashboards need, build a pre-aggregated table or materialized view once.

**Use approximations when allowed**

Exact COUNT(DISTINCT) on billions of rows needs a large shuffle. APPROX_COUNT_DISTINCT with HyperLogLog is typically within about 1 to 2 percent and much cheaper, which is fine for product analytics but not for finance.

**Concurrency and caching**

A query that is fast alone may be slow in a busy warehouse. Check queue time, slot or credit usage and workload management rules. Result caches make repeated queries instant, which also makes benchmarks misleading if you forget them.

**Window function instead of a self-join**

```sql
CREATE TABLE sales AS SELECT i AS id, i % 100 AS store, (i * 7) % 1000 AS amount FROM range(100000) t(i);
SELECT count(*) FROM (SELECT id, amount, max(amount) OVER (PARTITION BY store) AS best FROM sales) WHERE amount = best;
```

**Result:** 10000. One pass finds every sale equal to its store's maximum; a self-join against a grouped subquery would read the table twice.

**Semi-join instead of JOIN plus DISTINCT**

```sql
CREATE TABLE clicks AS SELECT i % 100 AS store FROM range(50000) t(i);
SELECT count(*) FROM (SELECT DISTINCT s.store FROM sales s JOIN clicks c ON s.store = c.store);
SELECT count(DISTINCT store) FROM sales s WHERE EXISTS (SELECT 1 FROM clicks c WHERE c.store = s.store);
```

**Result:** 100 both times. The JOIN version first builds 50 million row pairs and then removes duplicates; the EXISTS version stops at the first match.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Plans | EXPLAIN in Redshift and Athena | BigQuery query plan and execution details |
| Pruning | Redshift sort keys, Athena partitions | BigQuery partitioning and clustering |
| Pre-computation | Redshift materialized views | BigQuery materialized views and BI Engine |

## Examples

**SQL: see the plan with DuckDB**

```sql
CREATE TABLE orders AS SELECT i AS id, i % 1000 AS customer_id, DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS order_date, (i % 97) * 1.5 AS amount FROM range(200000) t(i);
SELECT count(*) FROM orders WHERE order_date >= DATE '2026-12-01';
SELECT count(*) FROM orders WHERE year(order_date) = 2026 AND month(order_date) = 12;
```

**Result:** both return 16968. They return the same answer, but only the first is a simple range on the raw column, which partition pruning, zone maps and indexes can use. Use EXPLAIN ANALYZE to compare plans.

**SQL: aggregate before joining**

```sql
CREATE TABLE customers AS SELECT i AS customer_id, 'c' || i AS name FROM range(1000) t(i);
WITH totals AS (SELECT customer_id, sum(amount) AS total FROM orders GROUP BY customer_id) SELECT count(*), round(sum(total), 1) FROM totals JOIN customers USING (customer_id);
```

**Result:** (1000, 14399128.5). The join sees 1,000 rows instead of 200,000.

**SQL: a join that multiplies rows**

```sql
CREATE TABLE addr AS SELECT customer_id, 'home' AS kind FROM customers UNION ALL SELECT customer_id, 'work' FROM customers;
SELECT count(*) FROM orders o JOIN addr a USING (customer_id);
```

**Result:** 400000. Two addresses per customer doubled the orders. Check key uniqueness before joining.

## Common Pitfalls

- SELECT * on wide tables in columnar engines
- Functions or casts on partition columns in WHERE
- Joining before filtering
- DISTINCT used to hide a bad join
- Stale statistics leading to bad join orders

## Interview Questions

**1. A warehouse query is slow. What do you check first?**

The plan: bytes scanned, partition pruning, the largest joins and sorts, spills, and estimated versus actual rows.

**2. Why is WHERE DATE(ts) = '2026-12-01' slower than a range?**

The function on the column can block pruning; use ts >= '2026-12-01' AND ts < '2026-12-02'.

**3. When does DISTINCT hint at a bug?**

When it is used to remove duplicates created by a join on a non-unique key.

## Interview Answers in Depth

**Walk me through optimizing a slow SQL query.**

**Strong answer:** I read the plan and the profile first. Then I check the bytes scanned and whether partition and cluster filters apply, the join order and cardinality, whether filters and aggregations can move before joins, expensive sorts and DISTINCTs, functions on filtered columns, and statistics. I change one thing, compare runtime, bytes and the result, and if many users run the same heavy logic I pre-aggregate it.

**Follow-up: the plan estimates 1,000 rows but there are 50 million.** Statistics are stale or the predicate is hard to estimate; refresh statistics, simplify the predicate, or force the join strategy if the engine allows it.

**Trap:** adding DISTINCT to fix duplicated totals instead of fixing the join grain.

**How is optimizing for BigQuery different from Postgres?**

**Strong answer:** BigQuery on demand bills by bytes scanned and has no indexes, so I minimize columns and use partitioning and clustering. Postgres is row-based with indexes, so I look at index use, selectivity and the planner's join methods. Both benefit from filtering early and correct join grain.

## Links

- Query Plans and Optimization
- Partitioning and Clustering
- Storage Layout Optimization
