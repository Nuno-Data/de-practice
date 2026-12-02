-- BigQuery Fundamentals

-- SQL: analytics practice in DuckDB
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 50), (2, 'Porto', 30), (3, 'Lisbon', 20)) AS t(id, city, total);
SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city;
-- Result: Lisbon 20, Porto 80

-- SQL: expand repeated items
CREATE TABLE nested_orders AS SELECT 10 AS order_id, [{'sku': 'A1', 'qty': 2}, {'sku': 'B2', 'qty': 1}] AS items;
SELECT order_id, item.sku, item.qty
FROM nested_orders, UNNEST(items) AS t(item)
ORDER BY item.sku;
-- Result: two rows for A1 and B2

-- SQL: keep the latest row
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 2)) AS t(id, city, version);
SELECT id, city FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
-- Result: 1 Lisbon
