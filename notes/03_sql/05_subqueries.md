# Subqueries

## Summary

A subquery is a query inside another query. It can return **one value, a set of values or a table**, and may depend on the outer row.

## Key Concepts

| Type | Returns | Typical place |
|---|---|---|
| Scalar | One value | SELECT, WHERE |
| Multi-row | One column | IN |
| Derived table | Rows and columns | FROM |
| Correlated | Depends on outer row | WHERE, SELECT |

- EXISTS tests for at least one row
- A derived table usually needs an alias

## Examples

**Scalar: compare with the average**

```sql
CREATE TABLE products (product_id INTEGER, category TEXT, price REAL);
CREATE TABLE sales (product_id INTEGER);
INSERT INTO products VALUES (1, 'Book', 10), (2, 'Book', 30), (3, 'Pen', 5), (4, 'Pen', 7);
INSERT INTO sales VALUES (1), (2), (2);
SELECT product_id FROM products WHERE price > (SELECT AVG(price) FROM products);
```

**Result:** 2

**Correlated: compare with the category average**

```sql
SELECT p.product_id FROM products AS p
WHERE p.price > (SELECT AVG(x.price) FROM products AS x WHERE x.category = p.category)
ORDER BY p.product_id;
```

**Result:** 2, 4

**EXISTS: products with sales**

```sql
SELECT p.product_id FROM products AS p
WHERE EXISTS (SELECT 1 FROM sales AS s WHERE s.product_id = p.product_id)
ORDER BY p.product_id;
```

**Result:** 1, 2

**Derived table: average number of sales per sold product**

```sql
SELECT AVG(sales_count)
FROM (SELECT product_id, COUNT(*) AS sales_count FROM sales GROUP BY product_id) AS x;
```

**Result:** 1.5

**Rewrite a correlated query with a window**

```sql
SELECT product_id
FROM (
    SELECT *, AVG(price) OVER (PARTITION BY category) AS category_average FROM products
) AS x
WHERE price > category_average ORDER BY product_id;
```

**Result:** 2, 4

**The NOT IN null trap**

```sql
INSERT INTO sales VALUES (NULL);
SELECT COUNT(*) FROM products WHERE product_id NOT IN (SELECT product_id FROM sales);
SELECT COUNT(*) FROM products AS p
WHERE NOT EXISTS (SELECT 1 FROM sales AS s WHERE s.product_id = p.product_id);
```

**Result:** NOT IN finds 0. NOT EXISTS correctly finds 2.

## Common Pitfalls

- Expecting one value from a subquery that returns several
- Using NOT IN with nullable data
- Nesting queries until they are hard to read
- Assuming every correlated subquery is slow without checking the plan

## Interview Questions

**1. What is a correlated subquery?**

One that refers to a row from the outer query.

**2. EXISTS or IN?**

EXISTS expresses row existence and avoids the NOT IN null trap in negative tests.

**3. Subquery or CTE?**

Choose for clarity and measure performance, because optimizers differ.

## Links

- CTEs and Recursive CTEs
- NULL Handling
