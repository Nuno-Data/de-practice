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

## Links

- Cloud Warehouses: Separating Storage and Compute
- Row vs Columnar Storage
