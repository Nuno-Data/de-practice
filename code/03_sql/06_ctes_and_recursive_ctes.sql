-- CTEs and Recursive CTEs

-- Chain transformation steps
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, status TEXT, total REAL);
INSERT INTO orders VALUES (1, 7, 'paid', 50), (2, 7, 'paid', 30), (3, 8, 'cancelled', 90);
WITH paid AS (
    SELECT * FROM orders WHERE status = 'paid'
), totals AS (
    SELECT customer_id, SUM(total) AS revenue FROM paid GROUP BY customer_id
)
SELECT * FROM totals WHERE revenue > 60;
-- Result: customer 7 with 80

-- Generate numbers
WITH RECURSIVE numbers(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 5
)
SELECT n FROM numbers;
-- Result: 1 to 5

-- Walk an organization chart
CREATE TABLE employees (id INTEGER, name TEXT, manager_id INTEGER);
INSERT INTO employees VALUES (1, 'Mia', NULL), (2, 'Leo', 1), (3, 'Zoe', 2);
WITH RECURSIVE chart AS (
    SELECT id, name, 0 AS depth, name AS path FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.id, e.name, c.depth + 1, c.path || ' > ' || e.name
    FROM employees AS e JOIN chart AS c ON e.manager_id = c.id
)
SELECT name, depth, path FROM chart ORDER BY depth;
-- Result: the last path is Mia > Leo > Zoe.

-- Fill missing dates (SQLite)
CREATE TABLE daily_sales (day TEXT, amount REAL);
INSERT INTO daily_sales VALUES ('2026-01-01', 10), ('2026-01-03', 30);
WITH RECURSIVE days(day) AS (
    SELECT '2026-01-01'
    UNION ALL
    SELECT DATE(day, '+1 day') FROM days WHERE day < '2026-01-03'
)
SELECT d.day, COALESCE(s.amount, 0) AS amount
FROM days AS d LEFT JOIN daily_sales AS s ON s.day = d.day ORDER BY d.day;
-- Result: January 2 is filled with 0.

-- Stop a cycle in a graph
CREATE TABLE edges (source TEXT, target TEXT);
INSERT INTO edges VALUES ('A', 'B'), ('B', 'C'), ('C', 'A');
WITH RECURSIVE reachable(node) AS (
    SELECT 'A'
    UNION
    SELECT e.target FROM edges AS e JOIN reachable AS r ON e.source = r.node
)
SELECT node FROM reachable ORDER BY node;
-- Result: A, B, C. UNION removes nodes already found.
