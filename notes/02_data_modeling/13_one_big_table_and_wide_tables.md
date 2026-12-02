# One Big Table and Wide Tables

## Summary

One Big Table combines measures and descriptive attributes in a **wide analytical dataset**. It can make common queries simple, but it still needs a declared grain and managed definitions.

## Key Concepts

| Aspect | One Big Table | Star schema |
|---|---|---|
| Joins for users | Few or none | Several |
| Duplication | Higher | Lower |
| Attribute changes | Rebuild or update many rows | Update a dimension or version |
| Reuse | Often purpose-specific | Shared dimensions |
| Best fit | Focused analytics | Broad governed analytics |

- Columnar databases can skip unused columns
- Wide tables are often built from a star rather than replacing it

## AWS and GCP

| Choice | AWS | GCP |
|---|---|---|
| Wide warehouse table | Redshift | BigQuery |
| Wide files | Parquet on S3 with Athena | Parquet on Cloud Storage with BigQuery |
| Nested records | Redshift SUPER | BigQuery STRUCT and ARRAY |
| Sparse operational rows | DynamoDB, Keyspaces | Bigtable, Firestore |

## Examples

**SQL: build a wide sales table**

```sql
CREATE TABLE fact_sales (order_id INTEGER, line_number INTEGER, product_id INTEGER, customer_id INTEGER, amount REAL);
CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, product TEXT, category TEXT);
CREATE TABLE dim_customer (customer_id INTEGER PRIMARY KEY, customer TEXT, city TEXT);
INSERT INTO fact_sales VALUES (10, 1, 1, 7, 40), (10, 2, 2, 7, 10), (11, 1, 1, 8, 20);
INSERT INTO dim_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO dim_customer VALUES (7, 'Ana', 'Porto'), (8, 'Rui', 'Lisbon');

CREATE TABLE obt_sales AS
SELECT f.order_id, f.line_number, f.amount, p.product, p.category, c.customer, c.city
FROM fact_sales AS f
LEFT JOIN dim_product AS p ON p.product_id = f.product_id
LEFT JOIN dim_customer AS c ON c.customer_id = f.customer_id;

SELECT city, category, SUM(amount) AS sales
FROM obt_sales GROUP BY city, category ORDER BY city, category;
```

**Result:** Lisbon Reading 20, Porto Office 10, Porto Reading 40

**SQL: check that joins did not multiply rows**

```sql
SELECT (SELECT COUNT(*) FROM fact_sales) AS source_rows,
       (SELECT COUNT(*) FROM obt_sales) AS wide_rows,
       (SELECT SUM(amount) FROM fact_sales) AS source_total,
       (SELECT SUM(amount) FROM obt_sales) AS wide_total;
```

**Result:** 3 rows and a total of 70 on both sides

**SQL: make a customer feature table**

```sql
SELECT customer,
       COUNT(DISTINCT order_id) AS orders,
       SUM(amount) AS revenue,
       SUM(CASE WHEN category = 'Reading' THEN amount ELSE 0 END) AS reading_revenue
FROM obt_sales
GROUP BY customer ORDER BY customer;
```

**Result:** Ana has 1 order, 50 revenue and 40 reading revenue. Rui has 1, 20 and 20.

## Common Pitfalls

- Having no declared grain
- Joining several one-to-many sources into one table
- Creating many overlapping wide tables with different metrics
- Exposing sensitive columns for convenience
- Assuming current dimension values also describe the past

## Interview Questions

**1. When would you use One Big Table?**

For a focused analytical workload where simple access outweighs duplication.

**2. Does it remove the need for modeling?**

No. Grain, definitions, history and tests still matter.

**3. How do you avoid double counting?**

Keep one grain, and aggregate other one-to-many data before joining.

## Links

- Denormalization
- Semantic Layer and Metrics
