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

## Deep Dive

**A subquery is a question inside a question**

The useful distinction is not where the subquery appears but whether it depends on the outer row. An independent subquery can be computed once. A correlated one is, in meaning, asked again for each outer row. Understanding this lets you predict both the result and the likely cost.

**Four shapes, four contracts**

| Shape | Contract | Fails when |
|---|---|---|
| Scalar | One column, at most one row | It returns two rows |
| Set with IN | One column, any rows | Nulls meet NOT IN |
| EXISTS | Any columns, only existence matters | Rarely |
| Derived table | A whole table | It has the wrong grain |

A scalar subquery that returns no row gives null, not an error. That can quietly turn a calculation into null. A scalar subquery that works in test can fail in production on the day a second matching row appears, so make uniqueness explicit.

**Correlated does not mean slow**

Optimizers can often rewrite a correlated subquery as a join or semi join, a step called decorrelation. A correlated EXISTS with an index on the inner key can be extremely fast, because it stops at the first match. But when the rewrite is not possible, the engine may really run the inner query once for each outer row. 100,000 outer rows times a 5 millisecond lookup is more than 8 minutes. The plan tells you which case you have.

**EXISTS and IN answer the same question, until nulls appear**

Without nulls they usually mean the same and get similar plans. With NOT IN, a single null in the list makes the comparison unknown for every value that does not match, so no row is returned. People lose hours to this, because the query runs and simply returns nothing. NOT EXISTS is the safe default.

**Subquery, join or window?**

- If you need columns from the other table, use a join
- If you only need to know whether a match exists, use EXISTS
- If you compare a row with its own group, a window function usually reads the data once
- If the logic has several steps, use CTEs so each step has a name

A join used only to test existence is a classic mistake. It multiplies rows when the other side has duplicates, and the DISTINCT added to repair it is extra work.

**LATERAL: a correlated derived table**

A normal derived table cannot see the outer row. LATERAL, called CROSS APPLY in SQL Server, can. It is perfect for the three latest orders of each customer, especially with an index that makes each lookup cheap. A window function is the alternative, and is often better when you need most customers anyway.

**The silent column trap**

In a subquery, a column name that does not exist in the inner table may resolve to the outer table. DELETE FROM orders WHERE id IN (SELECT id FROM staging) deletes every row with an id if staging has no id column, because id then refers to orders. Always qualify column names with an alias, and preview with SELECT before deleting.

**See the trap safely**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1), (2), (3)) AS t(id);
CREATE TABLE staging AS SELECT 2 AS order_id;

SELECT COUNT(*) AS surprising FROM orders WHERE id IN (SELECT id FROM staging);

SELECT COUNT(*) AS intended FROM orders AS o WHERE o.id IN (SELECT s.order_id FROM staging AS s);
```

**Result:** 3, then 1. In the first query, id silently means orders.id.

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

## Interview Answers in Depth

**What is a correlated subquery, and is it bad?**

**Strong answer:** It refers to the outer row, so logically it is evaluated per row. It is not automatically bad: optimizers often turn it into a join, and EXISTS with an index can be excellent. I look at the plan. If it truly runs per row on a large table, I rewrite it as a join to an aggregate or as a window function.

**Find employees who earn more than their department average.**

**Strong answer:** I can use a correlated average, or join to an aggregate per department, or a window AVG OVER (PARTITION BY department) and filter outside. I prefer the window: it reads the table once and is easy to read. I would also clarify how null salaries should be treated.

**Follow-up: and the highest earner in each department, with ties?** RANK keeps ties. ROW_NUMBER with a deterministic order keeps exactly one.

**Why would you replace a join with EXISTS?**

**Strong answer:** When I only need to test existence. EXISTS cannot multiply rows, expresses the intent, and lets the engine stop at the first match. A join would need DISTINCT if the other side has duplicates.

## Links

- CTEs and Recursive CTEs
- NULL Handling
