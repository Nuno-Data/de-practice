-- Photon and Query Optimization

-- SQL: reduce before joining
CREATE TABLE facts AS SELECT range % 100 AS customer_id, range AS amount FROM range(10000);
CREATE TABLE customers AS SELECT range AS customer_id, 'C' || range AS name FROM range(100);
WITH totals AS (SELECT customer_id, SUM(amount) AS total FROM facts GROUP BY customer_id)
SELECT COUNT(*), SUM(total) FROM totals JOIN customers USING (customer_id);
-- Result: 100 rows, with total 49995000
