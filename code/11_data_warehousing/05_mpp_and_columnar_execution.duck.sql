-- MPP and Columnar Execution

-- SQL: see the columns a scan uses
CREATE TABLE wide_sales AS
SELECT range AS id, range % 10 AS city_id, range * 2 AS amount, 'long text' AS notes FROM range(1000);
EXPLAIN SELECT city_id, SUM(amount) FROM wide_sales GROUP BY city_id;
SELECT COUNT(*) AS cities, SUM(total) AS total FROM (
    SELECT city_id, SUM(amount) AS total FROM wide_sales GROUP BY city_id
) AS x;
-- Result: the plan's scan needs city_id and amount. The totals are 10 cities and 999000.
