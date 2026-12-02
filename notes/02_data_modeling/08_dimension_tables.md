# Dimension Tables

## Summary

Dimensions give facts **context**: who, what, where, when and how. They provide the labels people use to filter, group and understand measures.

## Key Concepts

| Type | Purpose | Example |
|---|---|---|
| Conformed | Shared meaning | Product |
| Role-playing | Reused in several roles | Order and ship date |
| Junk | Groups small flags | Payment and gift flags |
| Degenerate | ID without its own table | Invoice number |
| Bridge | Resolves many-to-many | Customer segments |

- Use clear names and descriptive values
- Use special members such as **Unknown** and **Not applicable** for distinct missing cases
- Hierarchies can support drill-down, such as product to category

## AWS and GCP

| Physical choice | AWS Redshift | GCP BigQuery |
|---|---|---|
| Small dimension | Consider ALL distribution | Broadcast join chosen by the engine |
| Large dimension | Distribution and sort keys | Clustering |
| Catalog | Glue Data Catalog | Knowledge Catalog |

## Examples

**SQL: handle an unknown member**

```sql
CREATE TABLE dim_customer (customer_key INTEGER PRIMARY KEY, customer_id TEXT, name TEXT);
INSERT INTO dim_customer VALUES (-1, NULL, 'Unknown'), (1, 'C7', 'Ana');
CREATE TABLE stg_sales (order_id INTEGER, customer_id TEXT, amount REAL);
INSERT INTO stg_sales VALUES (10, 'C7', 20), (11, 'C99', 30);

SELECT s.order_id, COALESCE(c.customer_key, -1) AS customer_key
FROM stg_sales AS s
LEFT JOIN dim_customer AS c ON c.customer_id = s.customer_id
ORDER BY s.order_id;
```

**Result:** order 10 maps to 1, and order 11 maps to -1.

**SQL: use date in two roles**

```sql
CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, full_date TEXT);
CREATE TABLE fact_orders (order_id INTEGER, order_date_key INTEGER, ship_date_key INTEGER);
INSERT INTO dim_date VALUES (20260101, '2026-01-01'), (20260103, '2026-01-03');
INSERT INTO fact_orders VALUES (10, 20260101, 20260103);

SELECT f.order_id, od.full_date AS ordered, sd.full_date AS shipped
FROM fact_orders AS f
JOIN dim_date AS od ON od.date_key = f.order_date_key
JOIN dim_date AS sd ON sd.date_key = f.ship_date_key;
```

**Result:** order 10 was ordered on January 1 and shipped on January 3.

**SQL: generate a date dimension (SQLite)**

```sql
WITH RECURSIVE dates(day) AS (
    SELECT DATE('2026-01-01')
    UNION ALL
    SELECT DATE(day, '+1 day') FROM dates WHERE day < '2026-01-03'
)
SELECT CAST(STRFTIME('%Y%m%d', day) AS INTEGER) AS date_key, day,
       CASE WHEN STRFTIME('%w', day) IN ('0', '6') THEN 1 ELSE 0 END AS is_weekend
FROM dates;
```

**Result:** three dates, with January 3 marked as a weekend.

## Common Pitfalls

- Using unexplained codes as labels
- Dropping facts whose dimension record arrives late
- Repeating slightly different versions of a shared dimension
- Using one null to mean both unknown and not applicable

## Interview Questions

**1. What is a role-playing dimension?**

One dimension used several times with different meanings.

**2. What is a junk dimension?**

A small dimension that groups related low-cardinality flags.

**3. How do you handle late-arriving dimensions?**

Use an inferred or unknown member, then apply a documented correction.

## Links

- Slowly Changing Dimensions
- Star vs Snowflake Schema
