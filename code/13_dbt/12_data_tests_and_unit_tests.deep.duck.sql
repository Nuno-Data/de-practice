-- Data Tests and Unit Tests

-- A data test is a query for violations
CREATE OR REPLACE TABLE ord AS SELECT * FROM (VALUES (1, 100), (2, 50)) AS t(id, total);
CREATE OR REPLACE TABLE lines AS SELECT * FROM (VALUES (1, 60), (1, 40), (2, 45)) AS t(order_id, amount);
SELECT o.id, o.total, SUM(l.amount) AS line_total FROM ord AS o JOIN lines AS l ON l.order_id = o.id
GROUP BY o.id, o.total HAVING SUM(l.amount) <> o.total;
-- Result: order 2 has 50 but its lines sum to 45, so the test fails.
