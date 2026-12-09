-- Query Execution Order

-- See WHERE and HAVING differ
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 'paid', 50), ('Porto', 'cancelled', 500), ('Lisbon', 'paid', 80)) AS t(city, status, total);

SELECT city, SUM(total) AS revenue FROM sales WHERE status = 'paid' GROUP BY city HAVING SUM(total) > 60;

SELECT city, SUM(total) AS revenue FROM sales GROUP BY city HAVING SUM(total) > 60 ORDER BY city;
-- Result: the first returns only Lisbon 80. The second returns Lisbon 80 and Porto 550, because cancelled orders were included.
