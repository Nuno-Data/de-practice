-- Star vs Snowflake Schema

-- Two grains need a shared category
CREATE TABLE dim_product AS SELECT * FROM (VALUES (1, 'Novel', 'Books'), (2, 'Atlas', 'Books'), (3, 'Pen', 'Office')) AS t(product_key, name, category);
CREATE TABLE fact_sales AS SELECT * FROM (VALUES (1, 60), (2, 30), (3, 10)) AS t(product_key, amount);
CREATE TABLE fact_budget AS SELECT * FROM (VALUES ('Books', 100), ('Office', 5), ('Toys', 20)) AS t(category, budget);

WITH s AS (SELECT p.category, SUM(f.amount) AS sales FROM fact_sales AS f JOIN dim_product AS p USING (product_key) GROUP BY p.category)
SELECT category, COALESCE(s.sales, 0) AS sales, COALESCE(b.budget, 0) AS budget
FROM s FULL JOIN fact_budget AS b USING (category) ORDER BY category;
-- Result: Books 90 of 100, Office 10 of 5, Toys 0 of 20. The full join keeps categories that exist on only one side.
