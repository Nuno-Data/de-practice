# CTEs and Recursive CTEs

## Summary

A common table expression, or **CTE**, names a query within one statement. A **recursive CTE** repeatedly extends a result, making it useful for hierarchies and sequences.

## Key Concepts

- CTEs make transformation steps readable
- Several CTEs can build on each other
- A recursive CTE has an **anchor**, a **recursive step** and a **stopping condition**
- CTEs may be inlined or materialized depending on the database
- Some databases use WITH RECURSIVE, while SQL Server uses WITH

## Examples

**Chain transformation steps**

```sql
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, status TEXT, total REAL);
INSERT INTO orders VALUES (1, 7, 'paid', 50), (2, 7, 'paid', 30), (3, 8, 'cancelled', 90);
WITH paid AS (
    SELECT * FROM orders WHERE status = 'paid'
), totals AS (
    SELECT customer_id, SUM(total) AS revenue FROM paid GROUP BY customer_id
)
SELECT * FROM totals WHERE revenue > 60;
```

**Result:** customer 7 with 80

**Generate numbers**

```sql
WITH RECURSIVE numbers(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 5
)
SELECT n FROM numbers;
```

**Result:** 1 to 5

**Walk an organization chart**

```sql
CREATE TABLE employees (id INTEGER, name TEXT, manager_id INTEGER);
INSERT INTO employees VALUES (1, 'Mia', NULL), (2, 'Leo', 1), (3, 'Zoe', 2);
WITH RECURSIVE chart AS (
    SELECT id, name, 0 AS depth, name AS path FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.id, e.name, c.depth + 1, c.path || ' > ' || e.name
    FROM employees AS e JOIN chart AS c ON e.manager_id = c.id
)
SELECT name, depth, path FROM chart ORDER BY depth;
```

**Result:** the last path is Mia > Leo > Zoe.

**Fill missing dates (SQLite)**

```sql
CREATE TABLE daily_sales (day TEXT, amount REAL);
INSERT INTO daily_sales VALUES ('2026-01-01', 10), ('2026-01-03', 30);
WITH RECURSIVE days(day) AS (
    SELECT '2026-01-01'
    UNION ALL
    SELECT DATE(day, '+1 day') FROM days WHERE day < '2026-01-03'
)
SELECT d.day, COALESCE(s.amount, 0) AS amount
FROM days AS d LEFT JOIN daily_sales AS s ON s.day = d.day ORDER BY d.day;
```

**Result:** January 2 is filled with 0.

**Stop a cycle in a graph**

```sql
CREATE TABLE edges (source TEXT, target TEXT);
INSERT INTO edges VALUES ('A', 'B'), ('B', 'C'), ('C', 'A');
WITH RECURSIVE reachable(node) AS (
    SELECT 'A'
    UNION
    SELECT e.target FROM edges AS e JOIN reachable AS r ON e.source = r.node
)
SELECT node FROM reachable ORDER BY node;
```

**Result:** A, B, C. UNION removes nodes already found.

## Common Pitfalls

- Forgetting the stopping condition
- Using UNION ALL on cyclic data without cycle protection
- Assuming a CTE always stores its result
- Creating many CTEs that repeat heavy work

## Interview Questions

**1. Why use a CTE?**

To name and organize query steps, or to express recursion.

**2. What are the parts of a recursive CTE?**

An anchor, a recursive step and a condition that ends it.

**3. CTE or temporary table?**

A CTE belongs to one statement. A temporary table can be reused, indexed and measured.

## Links

- Subqueries
- Common Patterns: Deduplication, Gaps and Islands, Running Totals
