-- Redshift Fundamentals

-- SQL: aggregate in DuckDB
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 50), (2, 'Porto', 30), (3, 'Lisbon', 20)) AS t(id, city, total);
SELECT city, SUM(total) FROM orders GROUP BY city ORDER BY city;
-- Result: Lisbon 20, Porto 80

-- SQL: test an informational key
CREATE TABLE staged AS SELECT * FROM (VALUES (1), (1), (2)) AS t(id);
SELECT id, COUNT(*) FROM staged GROUP BY id HAVING COUNT(*) > 1;
-- Result: ID 1 appears twice.

-- SQL: keep the latest row
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 2)) AS t(id, city, version);
SELECT id, city FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
-- Result: 1 Lisbon
