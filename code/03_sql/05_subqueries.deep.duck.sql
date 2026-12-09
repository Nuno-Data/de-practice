-- Subqueries

-- See the trap safely
CREATE TABLE orders AS SELECT * FROM (VALUES (1), (2), (3)) AS t(id);
CREATE TABLE staging AS SELECT 2 AS order_id;

SELECT COUNT(*) AS surprising FROM orders WHERE id IN (SELECT id FROM staging);

SELECT COUNT(*) AS intended FROM orders AS o WHERE o.id IN (SELECT s.order_id FROM staging AS s);
-- Result: 3, then 1. In the first query, id silently means orders.id.
