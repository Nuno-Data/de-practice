-- Data Marts

-- SQL: sales and returns with a shared dimension
CREATE TABLE dim_product AS SELECT * FROM (VALUES (1, 'Book'), (2, 'Pen')) AS t(product_key, product);
CREATE TABLE fact_sales AS SELECT * FROM (VALUES (1, 100), (1, 50), (2, 20)) AS t(product_key, amount);
CREATE TABLE fact_returns AS SELECT * FROM (VALUES (1, 15)) AS t(product_key, amount);
WITH s AS (SELECT product_key, SUM(amount) AS sales FROM fact_sales GROUP BY product_key),
     r AS (SELECT product_key, SUM(amount) AS returned FROM fact_returns GROUP BY product_key)
SELECT p.product, COALESCE(s.sales, 0) AS sales, COALESCE(r.returned, 0) AS returned
FROM dim_product AS p LEFT JOIN s USING (product_key) LEFT JOIN r USING (product_key)
ORDER BY p.product;
-- Result: Book 150 and 15, Pen 20 and 0

-- SQL: expose a focused view
CREATE SCHEMA finance;
CREATE VIEW finance.product_revenue AS
SELECT product, SUM(amount) AS revenue FROM fact_sales JOIN dim_product USING (product_key) GROUP BY product;
SELECT * FROM finance.product_revenue ORDER BY product;
-- Result: Book 150, Pen 20

-- SQL: detect a nonconformed value
CREATE TABLE marketing_products AS SELECT * FROM (VALUES ('Books'), ('Pen')) AS t(product);
SELECT product FROM marketing_products EXCEPT SELECT product FROM dim_product;
-- Result: Books
