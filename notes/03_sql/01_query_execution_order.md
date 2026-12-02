# Query Execution Order

## Summary

SQL is written in one order but **logically evaluated** in another. This explains where aliases, aggregates and window functions can be used. The optimizer may run the work differently if the result is the same.

## Key Concepts

| Step | Clause | Purpose |
|---|---|---|
| 1 | FROM and JOIN | Build the input |
| 2 | WHERE | Filter rows |
| 3 | GROUP BY | Form groups |
| 4 | HAVING | Filter groups |
| 5 | Window functions and SELECT | Calculate output |
| 6 | DISTINCT | Remove duplicate output rows |
| 7 | ORDER BY | Sort |
| 8 | LIMIT or FETCH | Restrict rows |

- Some databases also offer **QUALIFY** to filter window results

## AWS and GCP

**Redshift and BigQuery both support QUALIFY:**

```text
SELECT city, order_id, total
FROM orders
WHERE status = 'paid'
QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC, order_id) = 1;
```

## Examples

**Follow each step**

```sql
CREATE TABLE orders (order_id INTEGER, city TEXT, status TEXT, total REAL);
INSERT INTO orders VALUES
    (1, 'Porto', 'paid', 50), (2, 'Porto', 'paid', 70),
    (3, 'Lisbon', 'paid', 80), (4, 'Lisbon', 'cancelled', 90);

SELECT city, SUM(total) AS revenue
FROM orders
WHERE status = 'paid'
GROUP BY city
HAVING SUM(total) > 100
ORDER BY revenue DESC
LIMIT 1;
```

**Result:** Porto 120

**Filter a window result in an outer query**

```sql
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC, order_id) AS rn
    FROM orders
)
SELECT city, order_id, total FROM ranked WHERE rn = 1 ORDER BY city;
```

**Result:** Lisbon order 4, Porto order 2

**Reuse a calculation through a CTE**

```sql
WITH priced AS (SELECT order_id, total * 1.23 AS gross FROM orders)
SELECT order_id, ROUND(gross, 2) FROM priced WHERE gross > 90 ORDER BY order_id;
```

**Result:** order 3 is 98.4, and order 4 is 110.7.

## Common Pitfalls

- Using an aggregate in WHERE
- Assuming a SELECT alias is available in WHERE
- Filtering a window function at the same query level
- Using LIMIT without a deterministic ORDER BY

## Interview Questions

**1. WHERE or HAVING?**

WHERE filters rows before grouping. HAVING filters groups.

**2. Is logical order the physical execution order?**

No. The optimizer may reorder work while preserving the result.

**3. Why can ORDER BY use a SELECT alias?**

It is logically evaluated after SELECT.

## Links

- Aggregations and GROUP BY
- Window Functions
