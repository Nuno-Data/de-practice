-- Data Quality Dimensions

-- Fan-out: duplicates created by a join
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 100.0), (2, 50.0)) AS t(order_id, amount);
CREATE TABLE addresses AS SELECT * FROM (VALUES (1, 'home'), (1, 'work'), (2, 'home')) AS t(order_id, kind);
SELECT SUM(o.amount) AS revenue FROM orders o JOIN addresses a USING (order_id);
-- Result: 250.0 instead of 150.0. The address table is not unique on order_id.
