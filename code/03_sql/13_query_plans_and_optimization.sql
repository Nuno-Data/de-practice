-- Query Plans and Optimization

-- See an index change the plan (SQLite)
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER, ordered_at TEXT, total REAL);
WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 1000)
INSERT INTO orders SELECT x, x % 100, '2026-01-01', x FROM n;
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7;
CREATE INDEX ix_orders_customer ON orders (customer_id, total);
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7;
-- Result: SCAN orders becomes SEARCH using a covering index.

-- Keep an indexed column unwrapped
CREATE INDEX ix_orders_date ON orders (ordered_at);
EXPLAIN QUERY PLAN SELECT order_id FROM orders WHERE SUBSTR(ordered_at, 1, 4) = '2026';
EXPLAIN QUERY PLAN SELECT order_id FROM orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2027-01-01';
-- Result: the function causes a scan, while the range can search the index.

-- Aggregate before joining
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO customers VALUES (1, 'Ana'), (2, 'Rui');
WITH totals AS (
    SELECT customer_id, SUM(total) AS revenue FROM orders GROUP BY customer_id
)
SELECT c.name, t.revenue
FROM customers AS c JOIN totals AS t ON t.customer_id = c.customer_id ORDER BY c.name;
-- Result: one total per customer, with a smaller join input
