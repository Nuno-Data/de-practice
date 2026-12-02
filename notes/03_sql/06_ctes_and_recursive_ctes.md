# CTEs and Recursive CTEs

## Summary

A common table expression, or **CTE**, names a query within one statement. A **recursive CTE** repeatedly extends a result, making it useful for hierarchies and sequences.

## Key Concepts

- CTEs make transformation steps readable
- Several CTEs can build on each other
- A recursive CTE has an **anchor**, a **recursive step** and a **stopping condition**
- CTEs may be inlined or materialized depending on the database
- Some databases use WITH RECURSIVE, while SQL Server uses WITH

## Deep Dive

**Why CTEs matter beyond style**

Reviewing a nested query means reading from the inside out. A CTE lets you read a transformation in the order you think: take paid orders, find the latest version, aggregate, join. In a team this is worth a lot, because each name states an intention that can be checked and tested separately. A good CTE name describes the grain or purpose, such as latest_orders, not temp1.

**Inlined or materialized?**

A CTE may be merged into the main query, as if you had written a subquery, or computed once and stored. This matters. When inlined, filters from the outer query can be pushed inside, so less data is read. When materialized, the work is done once, which helps if it is used several times, but outer filters may not reach inside. PostgreSQL 12 and later usually inline a CTE that is used once and has no side effects, and let you write MATERIALIZED or NOT MATERIALIZED. Other platforms decide differently, and some compute a CTE again for each reference. If a heavy CTE is used three times, check the plan before assuming it ran once.

**CTE, temporary table, view or model**

| Option | Lives for | Choose when |
|---|---|---|
| CTE | One statement | Naming steps |
| Temporary table | Session | Reuse, statistics, indexing, debugging |
| View | Until dropped | Sharing a definition |
| dbt model | Managed | Sharing tested data |

Temporary tables have one underrated advantage: the optimizer can collect real statistics on them. Breaking one huge query into two steps can turn a bad plan into a good one, because the second step no longer relies on multiplied estimation errors.

**How recursion actually runs**

The anchor runs once and produces the first rows. The recursive part then runs using only the rows produced by the previous step, not all rows so far. Its output becomes the input of the next step. It stops when a step returns nothing. This is breadth-first: level 1, then level 2, and so on. Knowing this explains both its power and its failures.

**Why recursion runs forever, and how to stop it**

With cyclic data, such as A reports to B and B reports to A, every step keeps producing rows. Protect yourself in three ways: carry the path and refuse nodes already visited, limit the depth, and fix the data. UNION instead of UNION ALL removes duplicate rows, but if your row also contains a growing depth or path, each row is different and UNION no longer protects you.

**Real uses in data engineering**

- Organization charts and category trees
- Bill of materials: how many screws are in one bicycle
- Generating a calendar to fill missing days
- Following referral or transaction chains

For a bill of materials you must multiply quantities along the path, then sum at the end. Summing too early is a common error.

**Alternatives to recursion**

If the hierarchy is read often and changes rarely, precompute it. A closure table stores every ancestor and descendant pair, which makes queries simple joins. A path column such as /1/4/9 makes subtree searches easy. Recursive queries over very deep or large graphs may be better in a graph engine.

**Bill of materials**

```sql
CREATE TABLE parts AS SELECT * FROM (VALUES ('bike', 'wheel', 2), ('wheel', 'spoke', 32), ('wheel', 'rim', 1), ('spoke', 'screw', 1)) AS t(parent, child, quantity);

WITH RECURSIVE needed AS (
    SELECT child, quantity FROM parts WHERE parent = 'bike'
    UNION ALL
    SELECT p.child, n.quantity * p.quantity FROM needed AS n JOIN parts AS p ON p.parent = n.child
)
SELECT child, SUM(quantity) AS total FROM needed GROUP BY child ORDER BY child;
```

**Result:** rim 2, screw 64, spoke 64, wheel 2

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

## Interview Answers in Depth

**Are CTEs faster than subqueries?**

**Strong answer:** Not inherently. They are mainly for readability. Depending on the database, a CTE is inlined, so it equals a subquery, or materialized, which can help reuse but may block filter pushdown. I check the plan, and for expensive steps used repeatedly I consider a temporary table, which also gives the optimizer statistics.

**Trap:** claiming CTEs are always cached.

**How does a recursive CTE work?**

**Strong answer:** An anchor query gives the starting rows. The recursive member joins to the rows from the previous iteration only. It repeats until an iteration returns no rows. I always think about cycles and add a visited path or depth limit.

**Follow-up: how would you find all reports under a manager?** Anchor on the manager, then join employees on manager_id, carrying the depth and the path.

**How do you review a 400-line query?**

**Strong answer:** I state the required grain, then follow each CTE and write down its grain and row count. I look for joins on non-unique keys, filters on the right side of left joins, nulls, and repeated logic. I check totals at each step, and I suggest splitting shared steps into tested models.

## Links

- Subqueries
- Common Patterns: Deduplication, Gaps and Islands, Running Totals
