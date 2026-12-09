-- Microsoft Fabric and OneLake

-- SQL: silver to gold
CREATE TABLE silver_orders AS SELECT * FROM (VALUES (1, 'PT', 20), (2, 'PT', 30), (3, 'ES', 10)) AS t(id, country, total);
CREATE TABLE gold_sales AS SELECT country, COUNT(*) AS orders, SUM(total) AS revenue FROM silver_orders GROUP BY country;
SELECT * FROM gold_sales ORDER BY country;
-- Result: ES 1 10, PT 2 50
