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

## Deep Dive

**SQL describes a result, not a procedure**

In Python you write the steps. In SQL you describe the result and the database decides the steps. That is why the language can be written in an order that reads like English, SELECT what FROM where, while its meaning is defined in another order. Confusion about aliases, aggregates and window functions almost always comes from reading a query top to bottom as if it were a program.

**Think of a pipeline of tables**

Each logical step takes a table and returns a table. FROM and JOIN produce one large table of candidate rows. WHERE removes rows. GROUP BY collapses rows so that each group becomes one row. HAVING removes groups. SELECT computes the output columns, including window functions. DISTINCT removes duplicate output rows. ORDER BY sorts, and LIMIT keeps a few. A clause can only see what the steps before it produced. Every rule follows from that sentence.

**Deriving the rules instead of memorizing them**

- WHERE cannot use SUM, because groups do not exist yet
- HAVING can use SUM, because grouping has happened
- WHERE usually cannot use a SELECT alias, because SELECT has not run yet
- ORDER BY can use the alias, because it runs later
- WHERE cannot filter ROW_NUMBER, because window functions run after HAVING
- After GROUP BY, a column that is neither grouped nor aggregated has no single value, so it is not allowed

Some databases relax these rules, for example by allowing aliases in GROUP BY or HAVING. Treat that as convenience, and write portable SQL when you are unsure.

**Logical order is not physical order**

The optimizer may do something entirely different if the result is guaranteed to be the same. It can push a WHERE condition below a join so that fewer rows are joined, use an index that already provides the sort order, or stop early for a LIMIT. This is why two queries that look different can have the same plan. It is also why you should not rely on evaluation order for safety. A condition such as b <> 0 AND a / b > 1 is not guaranteed to check the first part first in every database. Use NULLIF or CASE to protect the division.

**Where this saves real time**

Filter before aggregation whenever the condition concerns single rows. WHERE status = 'paid' removes rows before grouping, so less data is grouped. Putting a row-level condition in HAVING may still work, but it can aggregate data that was going to be thrown away. Similarly, a LIMIT does not make an aggregation cheaper, because the groups must be complete before the limit applies.

**LIMIT without ORDER BY**

A table has no inherent order. Without ORDER BY, LIMIT 10 means any 10 rows. The result may look stable for months and then change after an upgrade, a new index or a parallel plan. If ties are possible, add a unique column at the end of ORDER BY, or pages of results can overlap and skip rows.

**Read a query like an engineer**

1. Start at FROM and state what one row means after the joins
1. Apply WHERE and say which rows are gone
1. State the grain after GROUP BY
1. Only then read SELECT
1. Check whether ORDER BY is deterministic

**See WHERE and HAVING differ**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 'paid', 50), ('Porto', 'cancelled', 500), ('Lisbon', 'paid', 80)) AS t(city, status, total);

SELECT city, SUM(total) AS revenue FROM sales WHERE status = 'paid' GROUP BY city HAVING SUM(total) > 60;

SELECT city, SUM(total) AS revenue FROM sales GROUP BY city HAVING SUM(total) > 60 ORDER BY city;
```

**Result:** the first returns only Lisbon 80. The second returns Lisbon 80 and Porto 550, because cancelled orders were included.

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

## Interview Answers in Depth

**In what order is a SQL query executed?**

**Strong answer:** Logically: FROM and joins, WHERE, GROUP BY, HAVING, window functions and SELECT, DISTINCT, ORDER BY, then LIMIT. That explains why aggregates are not allowed in WHERE and why I filter window functions in an outer query or with QUALIFY. Physically, the optimizer may reorder the work as long as the result is the same, so for performance I look at the plan rather than at the text.

**Follow-up: so does the order in which I write joins matter?** For inner joins the optimizer is usually free to reorder them. For outer joins the order can change meaning.

**Trap:** saying the database always executes in that order physically.

**Why does my query fail when I filter on a column alias?**

**Strong answer:** WHERE is evaluated before SELECT, so the alias does not exist yet. I repeat the expression, or put it in a CTE and filter outside. ORDER BY works because it comes later.

**WHERE or HAVING, and does it affect performance?**

**Strong answer:** WHERE filters rows before grouping, HAVING filters groups afterwards. A row-level condition belongs in WHERE because it reduces the work. I use HAVING only for conditions on aggregates.

**Trap:** saying they are interchangeable.

## Links

- Aggregations and GROUP BY
- Window Functions
