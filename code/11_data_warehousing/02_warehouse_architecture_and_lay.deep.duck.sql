-- Warehouse Architecture and Layers

-- Publish with a swap
CREATE SCHEMA IF NOT EXISTS pub;
CREATE OR REPLACE TABLE pub.sales_v1 AS SELECT 1 AS id, 10 AS amount;
CREATE OR REPLACE VIEW pub.sales AS SELECT * FROM pub.sales_v1;
CREATE OR REPLACE TABLE pub.sales_v2 AS SELECT * FROM (VALUES (1, 10), (2, 15)) AS t(id, amount);
SELECT COUNT(*) = COUNT(DISTINCT id) AND MIN(amount) >= 0 AS safe FROM pub.sales_v2;
CREATE OR REPLACE VIEW pub.sales AS SELECT * FROM pub.sales_v2;
SELECT COUNT(*), SUM(amount) FROM pub.sales;
-- Result: safe is true, then 2 rows and 25

-- Find a join that multiplies
CREATE OR REPLACE TABLE o AS SELECT * FROM (VALUES (1, 100), (2, 50)) AS t(id, amount);
CREATE OR REPLACE TABLE pay AS SELECT * FROM (VALUES (1, 60), (1, 40), (2, 50)) AS t(order_id, paid);
SELECT COUNT(*) AS n, SUM(amount) AS wrong FROM o JOIN pay ON id = order_id;
SELECT COUNT(*) AS n, SUM(amount) AS correct
FROM o JOIN (SELECT order_id, SUM(paid) AS paid FROM pay GROUP BY order_id) AS p ON id = order_id;
-- Result: 3 rows and 250 is wrong. 2 rows and 150 is correct.
