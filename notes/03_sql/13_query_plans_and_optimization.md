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

## Links

- Indexes: B-Tree, Hash, LSM
- Query Optimization Checklist
