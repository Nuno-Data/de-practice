# Denormalization

## Summary

Denormalization deliberately stores redundant or precomputed data to make **reads simpler or faster**. The cost is extra storage and the work of keeping copies correct.

## Key Concepts

| Technique | Benefit | Cost |
|---|---|---|
| Copy attributes | Fewer joins | Updates in several places |
| Pre-aggregate | Faster reports | Refresh logic |
| Nested data | Keeps related records together | Harder partial updates |
| Wide table | Easy analysis | Duplication and unclear grain |

- Normalize first to understand dependencies, then denormalize for a measured need
- Preserve an authoritative source and a way to rebuild

## AWS and GCP

| Technique | AWS | GCP |
|---|---|---|
| Materialized view | Redshift materialized views | BigQuery materialized views |
| Nested data | Redshift SUPER | BigQuery STRUCT and ARRAY |
| Scheduled aggregate | Redshift scheduled query, dbt | BigQuery scheduled query, Dataform, dbt |
| Single-table design | DynamoDB | Firestore documents |

## Examples

**SQL: build a reporting table**

```sql
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL);
INSERT INTO customers VALUES (1, 'Porto'), (2, 'Lisbon');
INSERT INTO orders VALUES (10, 1, 50), (11, 1, 30), (12, 2, 20);

CREATE TABLE order_report AS
SELECT o.order_id, o.total, o.customer_id, c.city
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id;

SELECT city, SUM(total) AS revenue FROM order_report GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 80

**SQL: create an aggregate**

```sql
CREATE TABLE customer_totals AS
SELECT customer_id, COUNT(*) AS orders, SUM(total) AS revenue
FROM orders
GROUP BY customer_id;

SELECT * FROM customer_totals ORDER BY customer_id;
```

**Result:** customer 1 has 2 orders and 80. Customer 2 has 1 order and 20.

**SQL: reconcile it with the source**

```sql
SELECT
    (SELECT SUM(total) FROM orders) AS source_total,
    (SELECT SUM(revenue) FROM customer_totals) AS report_total;
```

**Result:** both are 100.

## Common Pitfalls

- Denormalizing before measuring a problem
- Copying changing values without defining current or historical meaning
- Refreshing only part of a dependent dataset
- Joining an aggregate back to detail and double counting

## Interview Questions

**1. Why denormalize?**

To improve read performance or usability when the trade-off is worthwhile.

**2. What is the main risk?**

Copies can become stale or inconsistent.

**3. How do you keep a denormalized table correct?**

Use one authoritative source, defined refreshes, tests and a rebuild path.

## Links

- One Big Table and Wide Tables
- Materialized Views and Caching
