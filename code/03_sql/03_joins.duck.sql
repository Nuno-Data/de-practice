-- Joins

-- See the multiplication and the fix
CREATE TABLE orders AS SELECT 1 AS order_id, 100 AS total;
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 60), (1, 40)) AS t(order_id, amount);
CREATE TABLE items AS SELECT * FROM (VALUES (1, 'A'), (1, 'B'), (1, 'C')) AS t(order_id, sku);

SELECT COUNT(*) AS row_count, SUM(o.total) AS wrong_total
FROM orders AS o JOIN payments AS p USING (order_id) JOIN items AS i USING (order_id);

WITH p AS (SELECT order_id, SUM(amount) AS paid FROM payments GROUP BY order_id),
     i AS (SELECT order_id, COUNT(*) AS item_count FROM items GROUP BY order_id)
SELECT o.total, p.paid, i.item_count FROM orders AS o JOIN p USING (order_id) JOIN i USING (order_id);
-- Result: the first query gives 6 rows and 600. The second gives 100, 100 and 3.
