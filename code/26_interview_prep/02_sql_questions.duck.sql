-- SQL Questions

-- Setup used by the answers below
CREATE TABLE sales AS SELECT * FROM (VALUES (1, 'books', 'A', 100), (2, 'books', 'B', 300), (3, 'books', 'C', 300), (4, 'books', 'D', 50), (5, 'games', 'E', 500), (6, 'games', 'F', 200)) AS t(id, category, product, revenue);
CREATE TABLE logins AS SELECT * FROM (VALUES (1, DATE '2026-12-01'), (1, DATE '2026-12-02'), (1, DATE '2026-12-03'), (1, DATE '2026-12-05'), (2, DATE '2026-12-01'), (2, DATE '2026-12-03')) AS t(user_id, day);
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'Ana', '2026-12-01 09:00'), (1, 'Ana M', '2026-12-03 10:00'), (2, 'Ben', '2026-12-02 08:00'), (3, 'Cy', '2026-12-02 08:00')) AS t(id, name, updated_at);
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1, DATE '2026-10-05', 120.0), (11, 2, DATE '2026-11-07', 150.0), (12, 1, DATE '2026-11-20', 90.0), (13, 2, DATE '2026-12-01', 300.0)) AS t(order_id, customer_id, order_date, amount);


-- Strong answer: DENSE_RANK keeps ties and does not skip ranks; filter in an outer query because window functions cannot be used in WHERE.
SELECT category, product, revenue FROM (SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rk FROM sales) WHERE rk <= 2 ORDER BY category, revenue DESC, product;
-- Result: books B 300, books C 300, books A 100, games E 500, games F 200. B and C tie for first, so A is second. With ROW_NUMBER only two books rows would return; with RANK, A would be rank 3 and be dropped. Ask which one the business wants.

-- Strong answer: Number rows per key by timestamp descending and keep row 1. Add a tie-breaker column so the result is deterministic.
SELECT id, name FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC, name) AS rn FROM customers) WHERE rn = 1 ORDER BY id;
-- Result: (1, Ana M), (2, Ben), (3, Cy). DuckDB, Snowflake and BigQuery also support QUALIFY rn = 1, which avoids the subquery.

-- Strong answer: Aggregate to months first, then LAG; guard against division by zero with NULLIF.
WITH m AS (SELECT date_trunc('month', order_date) AS month, sum(amount) AS revenue FROM orders GROUP BY 1) SELECT strftime(month, '%Y-%m') AS month, revenue, round(100 * (revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 1) AS growth_pct FROM m ORDER BY month;
-- Result: 2026-10 120 NULL, 2026-11 240 100.0, 2026-12 300 25.0. Mention that months with no orders are missing; join to a calendar table if they must appear as zero.

-- Strong answer: Gaps and islands: within a streak, the date minus its row number is constant, so it identifies the island.
WITH g AS (SELECT user_id, day, day - CAST(ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS INTEGER) AS grp FROM (SELECT DISTINCT user_id, day FROM logins)) SELECT user_id, max(n) AS longest FROM (SELECT user_id, grp, count(*) AS n FROM g GROUP BY ALL) GROUP BY user_id ORDER BY user_id;
-- Result: (1, 3), (2, 1). The DISTINCT protects against several logins on the same day.

-- Strong answer: NOT EXISTS is clear and safe with NULLs; NOT IN returns nothing if the subquery contains a NULL.
SELECT DISTINCT c.id FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
-- Result: 3. Only Cy has no orders.
