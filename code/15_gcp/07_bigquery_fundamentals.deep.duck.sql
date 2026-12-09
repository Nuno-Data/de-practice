-- BigQuery Fundamentals

-- UNNEST multiplies the order total
CREATE OR REPLACE TABLE o AS SELECT * FROM (VALUES (1, 100, [60, 40]), (2, 50, [50]), (3, 0, [])) AS t(id, total, lines);
SELECT SUM(total) AS wrong, COUNT(DISTINCT id) AS orders FROM o, UNNEST(lines) AS u(amount);
SELECT SUM(total) AS correct, COUNT(*) AS orders FROM o;
SELECT id, list_sum(lines) AS line_total FROM o ORDER BY id;
-- Result: wrong 250 with 2 orders, correct 150 with 3 orders. The last query works per row without multiplying.
