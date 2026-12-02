# Photon and Query Optimization

## Summary

Photon is Databricks' native vectorized query engine for supported work. Optimize **data read, movement, skew and plans** before relying on an engine setting.

## Key Concepts

| Problem | Response |
|---|---|
| Too much data | Filter and select |
| Poor layout | Improve clustering and files |
| Large shuffle | Aggregate or broadcast carefully |
| Skew | Find and treat hot keys |
| Stale estimates | Update statistics where appropriate |

- Unsupported operations may use another execution path
- Compare runtime, resources and correctness

## AWS and GCP

| Performance tool | AWS alternative | GCP alternative |
|---|---|---|
| Spark plans | EMR and Glue Spark UI | Managed Service for Apache Spark history |
| Warehouse plans | Redshift system views | BigQuery execution details |

## Examples

**Python: batch processing idea**

```python
import pyarrow as pa
import pyarrow.compute as pc

values = pa.array([10, -1, 20, None])
print(pc.sum(pc.filter(values, pc.greater(values, 0))).as_py())
```

**Output:** 30

**SQL: reduce before joining**

```sql
CREATE TABLE facts AS SELECT range % 100 AS customer_id, range AS amount FROM range(10000);
CREATE TABLE customers AS SELECT range AS customer_id, 'C' || range AS name FROM range(100);
WITH totals AS (SELECT customer_id, SUM(amount) AS total FROM facts GROUP BY customer_id)
SELECT COUNT(*), SUM(total) FROM totals JOIN customers USING (customer_id);
```

**Result:** 100 rows, with total 49995000

**Python: compare a controlled change**

```python
before = {"seconds": 40, "bytes": 1000, "rows": 50}
after = {"seconds": 25, "bytes": 400, "rows": 50}
print(before["rows"] == after["rows"], round(before["seconds"] / after["seconds"], 2))
```

**Output:** True 1.6

**Databricks SQL: inspect a plan**

```text
EXPLAIN FORMATTED
SELECT city, SUM(total) FROM main.sales.orders GROUP BY city;
```

## Common Pitfalls

- Comparing cold and warm cache results unfairly
- Adding compute before checking the plan
- Assuming every operation uses Photon

## Interview Questions

**1. What is Photon?**

A native vectorized engine for supported Databricks work.

**2. How do you optimize a query?**

Check correctness and baseline, inspect the plan, reduce the main work and measure again.

**3. Why compare bytes as well as time?**

Runtime alone may be affected by cache or concurrent work.

## Links

- Catalyst, Tungsten and Adaptive Query Execution
- Performance Tuning Method
