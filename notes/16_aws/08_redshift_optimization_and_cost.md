# Redshift Optimization and Cost

## Summary

Optimize Redshift through **less scanning, less movement, balanced data and controlled workloads**. Measure before changing keys or capacity.

## Key Concepts

| Area | Control |
|---|---|
| Sort key | Skip and order blocks |
| Distribution | Balance and join locality |
| Compression | Reduce storage and I/O |
| Materialized view | Reuse results |
| WLM or serverless limits | Control work |
| Concurrency scaling | Extra capacity where applicable |

- Automatic choices can be a good start
- Data movement can dominate joins

## AWS and GCP

| Need | AWS Redshift | GCP BigQuery |
|---|---|---|
| Layout | Sort and distribution | Partitioning and clustering |
| Workload control | WLM, serverless controls | Reservations and query limits |
| Query history | System views | Jobs views |

## Examples

**Python: measure distribution skew**

```python
rows = [100, 110, 90, 700]
print(round(max(rows) / (sum(rows) / len(rows)), 2))
```

**Output:** 2.8

**Python: choose join movement (illustrative)**

```python
large_gb, small_gb, nodes = 1000, 0.2, 8
broadcast, redistribute = small_gb * nodes, large_gb + small_gb
print(broadcast, redistribute, "broadcast" if broadcast < redistribute else "redistribute")
```

**Output:** 1.6 1000.2 broadcast

**SQL: compare daily work**

```sql
CREATE TABLE jobs AS SELECT * FROM (VALUES ('report', 30, 20), ('dashboard', 2, 500), ('backfill', 600, 1)) AS t(name, seconds_each, runs);
SELECT name, seconds_each * runs AS total_seconds FROM jobs ORDER BY total_seconds DESC;
```

**Result:** dashboard 1000, report 600, backfill 600. Order of the last two may vary.

**Redshift: inspect a plan**

```text
EXPLAIN
SELECT customer_id, SUM(total)
FROM analytics.orders
WHERE order_date >= '2026-01-01'
GROUP BY customer_id;
```

## Common Pitfalls

- Adding capacity before fixing heavy scans
- Choosing a skewed distribution key
- Ignoring frequent small queries

## Interview Questions

**1. Sort key or distribution key?**

Sort affects data order and skipping. Distribution affects node placement and joins.

**2. How do you find skew?**

Compare node or slice data and work.

**3. How do you reduce cost?**

Tune major work, choose suitable compute, limit use and attribute cost.

## Links

- MPP and Columnar Execution
- Reducing Warehouse and Compute Costs
