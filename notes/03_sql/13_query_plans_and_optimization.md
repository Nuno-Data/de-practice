# Query Plans and Optimization

## Summary

A query plan shows **how the database intends to run a query**. Optimization starts with measurement, then reduces the data read, moved and processed.

## Key Concepts

| Plan operation | Meaning |
|---|---|
| Table or sequential scan | Read many rows |
| Index scan or search | Use an index |
| Nested loop join | Look up matches for each row |
| Hash join | Build and probe a hash table |
| Merge join | Combine sorted inputs |
| Sort or exchange | Order or redistribute data |

- **Statistics** help estimate row counts
- **Selectivity** is the fraction of rows a filter keeps
- A **covering index** contains every column the query needs
- EXPLAIN shows a plan. EXPLAIN ANALYZE often runs the query

## Deep Dive

**Optimization is an investigation**

Guessing at indexes is like treating a patient without an examination. The plan is the examination. A good engineer can say which step dominates, why, and what would change if it were fixed. The question is never how to make SQL fast in general, but what this query spends its time on.

**How the optimizer thinks**

It considers many equivalent plans, estimates the cost of each from statistics, and picks the cheapest estimate. Statistics include row counts, distinct values, common values and histograms. From them it estimates how many rows survive each step. Those estimates are multiplied as the plan grows, so errors grow too. It also commonly assumes columns are independent: city = 'Porto' and country = 'PT' are estimated as if unrelated, although one implies the other, so the estimate is far too low.

**Read a plan in this order**

1. Find the step with the most time, or the most rows or bytes
1. Compare estimated and actual rows there and below
1. Look for scans that read much and keep little
1. Look for sorts and hashes that spill to disk
1. Look for data movement and uneven workers
1. Only then think about a fix

Read from the innermost step outward, because that is where rows begin. A step that looks slow may only be waiting for its input, so know whether the times shown include the children.

**Symptoms and causes**

| You see | Likely cause | Try |
|---|---|---|
| Estimate 10, actual 1,000,000 | Stale statistics or correlation | Refresh or extend statistics, split the query |
| Full scan, few rows kept | No usable index or pruning | Range condition, index, partition |
| Nested loop over many rows | Bad estimate or no index | Fix estimate, add index |
| Spill to disk | Memory too small for sort or hash | Reduce rows and columns, then memory |
| One worker much slower | Skew | Treat the hot key |
| Many small reads | Too many small files | Compact |

**Indexes: what you pay**

Each index must be updated on every write, uses memory and storage, and makes the optimizer consider more plans. A composite index on (customer_id, ordered_at) supports filtering by customer, and by customer and date, but not efficiently by date alone. Put equality columns first and the range column after them. If the index also contains the selected columns, the table may not be visited at all.

**In a warehouse, think in bytes**

Cloud warehouses usually have no traditional indexes for analytics. What matters is how many bytes are read and moved. Select only needed columns, filter on partition and cluster columns, aggregate before joining, and avoid sorting the whole result. The cost of a query and its speed usually improve together.

**Rewrites that often help**

- Filter and aggregate before joining
- Replace a correlated subquery that runs per row
- Replace SELECT DISTINCT that only repairs a bad join
- Use EXISTS instead of joining to test existence
- Split a huge query and store the intermediate result
- Replace OR across columns with UNION ALL, removing overlap
- Compute several measures in a single pass with CASE

**How to measure honestly**

Run more than once, because the first run may read from disk and the second from cache. Use realistic data volumes, because a plan that is good for a thousand rows may be terrible for a billion. Compare rows read and bytes, not only seconds. Change one thing at a time. And check that the result is identical, because the fastest wrong query is useless.

**When to stop**

A query that takes 30 seconds once a day costs nothing. A query that takes 2 seconds and runs 50,000 times a day deserves your attention. Multiply duration by frequency before you spend an afternoon.

**Correlated columns break independence**

```sql
CREATE TABLE customers AS SELECT range AS id, CASE WHEN range % 10 = 0 THEN 'Porto' ELSE 'Paris' END AS city, CASE WHEN range % 10 = 0 THEN 'PT' ELSE 'FR' END AS country FROM range(1000);

SELECT COUNT(*) FILTER (WHERE city = 'Porto') / 1000.0 AS p_city,
       COUNT(*) FILTER (WHERE country = 'PT') / 1000.0 AS p_country,
       COUNT(*) FILTER (WHERE city = 'Porto') * COUNT(*) FILTER (WHERE country = 'PT') / 1000.0 AS independent_estimate,
       COUNT(*) FILTER (WHERE city = 'Porto' AND country = 'PT') AS actual
FROM customers;
```

**Result:** each condition keeps 10 percent. Assuming independence predicts 10 rows, while 100 actually match.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse plan | Redshift EXPLAIN | BigQuery query execution details |
| Warehouse layout | Sort and distribution keys | Partitioning and clustering |
| Query history | Redshift system views | BigQuery INFORMATION_SCHEMA jobs views |
| Operational database | Performance Insights features in CloudWatch | Cloud SQL Query Insights |

## Examples

**See an index change the plan (SQLite)**

```sql
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER, ordered_at TEXT, total REAL);
WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 1000)
INSERT INTO orders SELECT x, x % 100, '2026-01-01', x FROM n;
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7;
CREATE INDEX ix_orders_customer ON orders (customer_id, total);
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7;
```

**Result:** SCAN orders becomes SEARCH using a covering index.

**Keep an indexed column unwrapped**

```sql
CREATE INDEX ix_orders_date ON orders (ordered_at);
EXPLAIN QUERY PLAN SELECT order_id FROM orders WHERE SUBSTR(ordered_at, 1, 4) = '2026';
EXPLAIN QUERY PLAN SELECT order_id FROM orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2027-01-01';
```

**Result:** the function causes a scan, while the range can search the index.

**Aggregate before joining**

```sql
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO customers VALUES (1, 'Ana'), (2, 'Rui');
WITH totals AS (
    SELECT customer_id, SUM(total) AS revenue FROM orders GROUP BY customer_id
)
SELECT c.name, t.revenue
FROM customers AS c JOIN totals AS t ON t.customer_id = c.customer_id ORDER BY c.name;
```

**Result:** one total per customer, with a smaller join input

**PostgreSQL: measure a query**

```text
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 7;
```

**Warehouse: prune a partitioned table**

```text
SELECT customer_id, SUM(total)
FROM orders
WHERE order_date >= DATE '2026-01-01'
  AND order_date < DATE '2026-02-01'
GROUP BY customer_id;
```

**Tuning checklist**

1. Confirm the result and baseline
1. Read the actual plan
1. Find the largest scan, shuffle or estimate error
1. Change one thing
1. Compare time, work and cost

## Common Pitfalls

- Adding indexes without considering write cost
- Tuning from runtime alone while ignoring cache effects
- Running EXPLAIN ANALYZE on a data-changing statement carelessly
- Assuming a full scan is always bad

## Interview Questions

**1. How do you tune a slow query?**

Measure, inspect the plan, find the dominant work, change one thing and compare.

**2. When is a full scan reasonable?**

For a small table, or when the query needs a large fraction of rows.

**3. Why might the optimizer choose a poor plan?**

Stale statistics, skew, correlated columns or difficult predicates can mislead estimates.

## Interview Answers in Depth

**A query became slow overnight. How do you approach it?**

**Strong answer:** I ask what changed: data volume, a deployment, statistics, configuration or concurrent load. I check whether it is waiting, for a lock or a queue, or working. Then I read the actual plan and compare it with an earlier one. I look at the dominant step and at estimated against actual rows. I form one hypothesis, test one change, verify that the result is identical, and measure again. Finally I add monitoring, so we notice earlier next time.

**Trap:** adding an index in the first sentence.

**When would you not add an index?**

**Strong answer:** When the filter keeps a large part of the table, when the table is small, when writes dominate, when a similar index exists, or on a platform that does not use such indexes. An index must repay its write, memory and storage cost.

**What do you look for in an execution plan?**

**Strong answer:** The dominant operator, estimated against actual rows, scan types and filters, join algorithms and order, sorts and spills, and, in distributed systems, data movement and skew. A big estimation error usually explains the rest.

**How do you reduce the cost of a warehouse query?**

**Strong answer:** Read fewer bytes: select columns, prune partitions, cluster on common filters, aggregate early, materialize repeated work and limit exploratory scans. I prioritize by cost per run times frequency, then confirm the saving.

## Links

- Indexes: B-Tree, Hash, LSM
- Query Optimization Checklist
