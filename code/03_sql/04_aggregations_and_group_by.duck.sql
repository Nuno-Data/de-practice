-- Aggregations and GROUP BY

-- Distinct counts do not add up
CREATE TABLE visits AS SELECT * FROM (VALUES ('Mon', 1), ('Mon', 2), ('Tue', 2), ('Tue', 3)) AS t(day, customer_id);

SELECT SUM(n) AS wrong_total FROM (SELECT day, COUNT(DISTINCT customer_id) AS n FROM visits GROUP BY day) AS x;

SELECT COUNT(DISTINCT customer_id) AS correct_total FROM visits;
-- Result: 4, then 3, because customer 2 came on both days.
