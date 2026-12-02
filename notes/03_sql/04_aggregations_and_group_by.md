# Aggregations and GROUP BY

## Summary

Aggregation turns many rows into summary values. **GROUP BY** defines the grain of the result.

## Key Concepts

| Function | Meaning |
|---|---|
| COUNT(*) | All rows |
| COUNT(column) | Non-null values |
| COUNT(DISTINCT column) | Distinct non-null values |
| SUM, AVG | Total, average |
| MIN, MAX | Smallest, largest |

- Aggregates generally ignore nulls, except COUNT(*)
- HAVING filters groups
- ROLLUP, CUBE and GROUPING SETS calculate several grouping levels in supporting databases

## AWS and GCP

| Feature | AWS Redshift | GCP BigQuery |
|---|---|---|
| ROLLUP | Supported | Supported |
| Approximate distinct | APPROXIMATE COUNT(DISTINCT x) | APPROX_COUNT_DISTINCT(x) |
| Combine text | LISTAGG | STRING_AGG |

## Examples

**Compare counts**

```sql
CREATE TABLE sales (sale_id INTEGER, city TEXT, customer_id INTEGER, amount REAL);
INSERT INTO sales VALUES
    (1, 'Porto', 1, 50), (2, 'Porto', 1, 30), (3, 'Lisbon', 2, 20), (4, 'Lisbon', NULL, 10);
SELECT COUNT(*), COUNT(customer_id), COUNT(DISTINCT customer_id) FROM sales;
```

**Result:** 4, 3, 2

**Group and filter**

```sql
SELECT city, COUNT(*) AS sales, SUM(amount) AS revenue, AVG(amount) AS average
FROM sales GROUP BY city HAVING SUM(amount) >= 50;
```

**Result:** Porto, 2 sales, 80 revenue, 40 average

**Conditional aggregation**

```sql
SELECT city,
    SUM(CASE WHEN amount >= 25 THEN 1 ELSE 0 END) AS large_sales,
    SUM(CASE WHEN amount < 25 THEN 1 ELSE 0 END) AS small_sales
FROM sales GROUP BY city ORDER BY city;
```

**Result:** Lisbon 0 and 2, Porto 2 and 0

**Create a total row portably**

```sql
SELECT city, SUM(amount) AS revenue FROM sales GROUP BY city
UNION ALL
SELECT 'All cities', SUM(amount) FROM sales
ORDER BY revenue;
```

**Result:** Lisbon 30, Porto 80, All cities 110

**ROLLUP (PostgreSQL, SQL Server, Snowflake and others)**

```text
SELECT city, SUM(amount) AS revenue
FROM sales
GROUP BY ROLLUP (city);
```

**Weighted average**

```sql
CREATE TABLE prices (price REAL, quantity INTEGER);
INSERT INTO prices VALUES (10, 1), (20, 9);
SELECT AVG(price), SUM(price * quantity) / SUM(quantity) FROM prices;
```

**Result:** simple average 15, weighted average 19

## Common Pitfalls

- Using COUNT(column) when counting rows
- Selecting a non-grouped column
- Averaging averages without weights
- Forgetting that SUM over no rows returns NULL

## Interview Questions

**1. COUNT(*) or COUNT(column)?**

COUNT(*) counts rows. COUNT(column) counts non-null values.

**2. How do you pivot categories?**

Use conditional aggregation or a platform PIVOT feature.

**3. How do you calculate a correct overall rate?**

Sum the numerators and divide by the sum of the denominators.

## Links

- Grain and Fact Tables
- Window Functions
