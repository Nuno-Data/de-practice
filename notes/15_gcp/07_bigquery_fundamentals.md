# BigQuery Fundamentals

## Summary

BigQuery is a managed analytical warehouse with separate storage and compute controls. Learn **projects, datasets, jobs, nested data, loads and permissions**.

## Key Concepts

| Item | Purpose |
|---|---|
| Dataset | Container with a location |
| Table or view | Queryable object |
| Job | Query, load, export or copy |
| Slot | Query processing capacity |
| STRUCT | Nested fields |
| ARRAY | Repeated values |

- A user needs permission to run a job and to read the data
- Standard SQL uses fully qualified project, dataset and table names

## Deep Dive

**How it is built**

Storage: Capacitor columnar files in Colossus. Compute: Dremel, with slots. Network: Jupiter, quick enough to separate both. Shuffle in a separate memory service. A query becomes stages, stages become work units, slots take them. You never see machines, you see slots and bytes. Explaining these four names simply is enough for most interviews.

**A slot**

A unit of compute, roughly a virtual CPU with memory. A query with 10,000 work units and 500 slots runs in 20 waves. Slots are shared fairly between queries of a reservation or project. If a query takes long with few slots, it is waiting for capacity. If it has many and still takes long, it has skew, a sequential stage or a huge join.

**Datasets, location, jobs**

A dataset fixes location and default expiry. Every action is a job with an ID. You may choose the job ID: retry of the same ID does not run twice. A simple idempotency that few know.

**Nested data is a feature**

Orders with an array of lines avoid a join and keep one row per order. UNNEST expands. Trap: after UNNEST, SUM(order_total) counts an order once per line. Use a subquery over the array, or aggregate before. Also CROSS JOIN UNNEST drops orders with empty arrays, LEFT JOIN UNNEST keeps them.

**Loading**

Batch load from Cloud Storage is free of compute charge in the shared pool and atomic. Storage Write API: streaming with exactly once by stream offsets, or batch commit of pending streams. The older insertAll has best-effort deduplication. External and Lakehouse tables read files without loading. Small DML per row is an anti-pattern: thousands of single inserts make thousands of jobs.

**DML and transactions**

Snapshot isolation. Concurrent inserts fine. Conflicting updates or merges on the same table may queue or fail, especially in the same partitions. MERGE with several source rows per target fails. Multi-statement transactions exist.

**Types that bite**

NUMERIC for money, FLOAT64 gives 0.1 + 0.2. TIMESTAMP is an instant, DATETIME has no zone. DATE(ts) uses UTC, so Lisbon summer sales after midnight move to another day. INT64 division gives FLOAT64, use DIV for integer. SAFE_CAST and SAFE_DIVIDE return null in place of an error, which may hide bad data: count these nulls.

**Time travel, clones, snapshots**

7 days by default (2 to 7 configurable) plus 7 days fail-safe. FOR SYSTEM_TIME AS OF for reading. Snapshot tables keep a cheap read-only copy, clones are writable and store only differences. To undo a bad DELETE: create the table from the state before.

**Security**

IAM at project, dataset, table. Column-level by policy tags, with masking. Row access policies. Authorized views and datasets let users see a view without access to its tables. Note: if a table has any row policy, users matching none see zero rows and no error. That is confusing in practice.

**Not for**

Single-row lookups in milliseconds, frequent single-row updates, application backend. Every query has overhead of some hundred milliseconds up to seconds.

**UNNEST multiplies the order total**

```sql
CREATE OR REPLACE TABLE o AS SELECT * FROM (VALUES (1, 100, [60, 40]), (2, 50, [50]), (3, 0, [])) AS t(id, total, lines);
SELECT SUM(total) AS wrong, COUNT(DISTINCT id) AS orders FROM o, UNNEST(lines) AS u(amount);
SELECT SUM(total) AS correct, COUNT(*) AS orders FROM o;
SELECT id, list_sum(lines) AS line_total FROM o ORDER BY id;
```

**Result:** wrong 250 with 2 orders, correct 150 with 3 orders. The last query works per row without multiplying.

**Waves of work units**

```python
import math

def seconds(units, slots, per_unit):
    return math.ceil(units / slots) * per_unit

print(seconds(10_000, 500, 2), seconds(10_000, 2000, 2))
```

**Output:** 40 10

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| File SQL | Athena | BigQuery external tables |
| Transformations | dbt, Redshift SQL | Dataform, dbt, BigQuery SQL |

## Examples

**SQL: analytics practice in DuckDB**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 50), (2, 'Porto', 30), (3, 'Lisbon', 20)) AS t(id, city, total);
SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 80

**SQL: expand repeated items**

```sql
CREATE TABLE nested_orders AS SELECT 10 AS order_id, [{'sku': 'A1', 'qty': 2}, {'sku': 'B2', 'qty': 1}] AS items;
SELECT order_id, item.sku, item.qty
FROM nested_orders, UNNEST(items) AS t(item)
ORDER BY item.sku;
```

**Result:** two rows for A1 and B2

**SQL: keep the latest row**

```sql
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 2)) AS t(id, city, version);
SELECT id, city FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
```

**Result:** 1 Lisbon

**BigQuery: parameterized query**

```text
SELECT order_id, total
FROM `project.sales.orders`
WHERE order_date >= @start_date
  AND order_date < @end_date;
```

**BigQuery: nested data**

```text
SELECT o.order_id, item.sku, item.quantity
FROM `project.sales.orders` AS o
CROSS JOIN UNNEST(o.items) AS item;
```

## Common Pitfalls

- Querying data in an incompatible location
- Using SELECT * on wide tables
- Granting data access but not job permission

## Interview Questions

**1. Dataset or table?**

A dataset contains and locates tables and views.

**2. Why use nested data?**

To keep related repeated records together when access patterns fit.

**3. What is a slot?**

A unit of query processing capacity.

## Interview Answers in Depth

**How does BigQuery work internally?**

**Strong answer:** Columnar storage separated from compute, a query is split in stages and work units that run on slots, data moves by a separate shuffle service over a fast network, and the result is combined. Performance comes from reading few columns and partitions, and from limiting shuffle.

**Follow-up: what is a slot?** A share of CPU, memory and I/O. Queries compete for them.

**How do you load data exactly once?**

**Strong answer:** Batch loads with a fixed job ID or a partition replacement, or the Storage Write API with offsets. Then business deduplication by key because sources may repeat.

**Trap:** saying streaming inserts are exactly once.

**A user sees no rows and no error. Why?**

**Strong answer:** A row access policy that does not include them, a partition filter default, a view filter or an empty location copy. I check policies first.

## Links

- Cloud Warehouses: Separating Storage and Compute
- Row vs Columnar Storage
