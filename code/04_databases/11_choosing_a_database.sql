-- Choosing a Database

-- SQL: prove the critical query on realistic data
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, ordered_at TEXT, total REAL);
WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 1000)
INSERT INTO orders SELECT x, x % 50, '2026-01-01', x FROM n;
CREATE INDEX ix_orders_customer_date ON orders (customer_id, ordered_at);
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 7 ORDER BY ordered_at DESC LIMIT 20;
-- Result: the query searches the index without a separate sort.
