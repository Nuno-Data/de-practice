# Dimensional Modeling (Kimball)

## Summary

Dimensional modeling organizes analytics into **facts**, which measure business processes, and **dimensions**, which describe them. Its goal is clear business meaning and efficient analysis.

## Key Concepts

**Four design steps**

1. Choose the business process
1. Declare the grain
1. Identify the dimensions
1. Identify the facts
- A **conformed dimension** has the same meaning across business processes
- The **bus matrix** maps processes to shared dimensions
- A date dimension makes calendars and reporting periods consistent

| Process | Date | Customer | Product | Store |
|---|---|---|---|---|
| Sales | Yes | Yes | Yes | Yes |
| Returns | Yes | Yes | Yes | Yes |
| Inventory | Yes | No | Yes | Yes |

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Transformations | Redshift SQL, Glue, dbt | BigQuery SQL, Dataform, dbt |
| BI and metrics | AWS Quick Sight | Looker |

## Examples

**SQL: build and query a small star**

```sql
CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, full_date TEXT, month TEXT);
CREATE TABLE dim_product (product_key INTEGER PRIMARY KEY, name TEXT, category TEXT);
CREATE TABLE fact_sales (
    date_key INTEGER REFERENCES dim_date (date_key),
    product_key INTEGER REFERENCES dim_product (product_key),
    order_id INTEGER,
    line_number INTEGER,
    quantity INTEGER,
    sales_amount REAL,
    PRIMARY KEY (order_id, line_number)
);
INSERT INTO dim_date VALUES (20260101, '2026-01-01', '2026-01'), (20260201, '2026-02-01', '2026-02');
INSERT INTO dim_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO fact_sales VALUES
    (20260101, 1, 10, 1, 2, 40), (20260101, 2, 10, 2, 5, 10),
    (20260201, 1, 11, 1, 1, 20);

SELECT d.month, p.category, SUM(f.sales_amount) AS sales
FROM fact_sales AS f
JOIN dim_date AS d ON d.date_key = f.date_key
JOIN dim_product AS p ON p.product_key = f.product_key
GROUP BY d.month, p.category
ORDER BY d.month, p.category;
```

**Result:** January Office 10, January Reading 40, February Reading 20

**SQL: drill across two facts safely**

```sql
CREATE TABLE fact_returns (date_key INTEGER, product_key INTEGER, return_amount REAL);
INSERT INTO fact_returns VALUES (20260101, 1, 5);

WITH sales AS (
    SELECT product_key, SUM(sales_amount) AS sales FROM fact_sales GROUP BY product_key
), returns AS (
    SELECT product_key, SUM(return_amount) AS returned FROM fact_returns GROUP BY product_key
)
SELECT p.name, COALESCE(s.sales, 0) AS sales, COALESCE(r.returned, 0) AS returned
FROM dim_product AS p
LEFT JOIN sales AS s ON s.product_key = p.product_key
LEFT JOIN returns AS r ON r.product_key = p.product_key
ORDER BY p.name;
```

**Result:** Book has 60 sales and 5 returned. Pen has 10 and 0.

## Common Pitfalls

- Choosing dimensions before declaring grain
- Modeling only one report instead of a business process
- Giving the same dimension different meanings
- Joining two fact tables before aggregating them

## Interview Questions

**1. What are Kimball's four steps?**

Process, grain, dimensions and facts.

**2. What is a conformed dimension?**

A shared dimension with consistent keys, attributes and meaning.

**3. How do you compare two facts?**

Aggregate each to a common grain, then join through conformed dimensions.

## Links

- Grain and Fact Tables
- Dimension Tables
