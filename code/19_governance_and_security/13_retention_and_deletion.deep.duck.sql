-- Retention and Deletion

-- Retention by schedule with anonymization
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'c7', 'Porto', DATE '2023-05-01', 40.0), (2, 'c8', 'Porto', DATE '2023-05-01', 60.0), (3, 'c7', 'Faro', DATE '2026-11-30', 25.0)) AS t(id, customer, store, day, total);
CREATE TABLE history AS SELECT store, day, COUNT(*) AS orders, SUM(total) AS revenue FROM orders WHERE day < DATE '2026-12-04' - INTERVAL 3 YEAR GROUP BY store, day;
DELETE FROM orders WHERE day < DATE '2026-12-04' - INTERVAL 3 YEAR;
SELECT (SELECT COUNT(*) FROM orders) AS detail_rows, (SELECT revenue FROM history) AS kept_revenue;
-- Result: 1 detail row, revenue 100.0 kept as an aggregate without customers
