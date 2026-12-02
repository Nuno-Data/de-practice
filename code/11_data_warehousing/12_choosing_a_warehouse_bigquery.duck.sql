-- Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric

-- SQL: a repeatable benchmark query
CREATE TABLE facts AS
SELECT range AS id, range % 100 AS customer_id, range % 10 AS city_id, range % 50 AS amount FROM range(100000);
SELECT city_id, COUNT(*) AS n, SUM(amount) AS total
FROM facts WHERE customer_id < 10
GROUP BY city_id ORDER BY city_id LIMIT 3;
-- Result: each of the first three cities has 1000 rows, with totals 0, 1000 and 2000.
