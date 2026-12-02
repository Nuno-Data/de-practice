-- Star vs Snowflake Schema

-- SQL: star query
CREATE TABLE star_product (product_key INTEGER PRIMARY KEY, name TEXT, category TEXT);
CREATE TABLE fact_sales (product_key INTEGER, amount REAL);
INSERT INTO star_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO fact_sales VALUES (1, 40), (1, 20), (2, 10);

SELECT p.category, SUM(f.amount) AS sales
FROM fact_sales AS f
JOIN star_product AS p ON p.product_key = f.product_key
GROUP BY p.category ORDER BY p.category;


-- SQL: equivalent snowflake query
CREATE TABLE category (category_key INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE snow_product (product_key INTEGER PRIMARY KEY, name TEXT, category_key INTEGER);
INSERT INTO category VALUES (1, 'Reading'), (2, 'Office');
INSERT INTO snow_product VALUES (1, 'Book', 1), (2, 'Pen', 2);

SELECT c.name AS category, SUM(f.amount) AS sales
FROM fact_sales AS f
JOIN snow_product AS p ON p.product_key = f.product_key
JOIN category AS c ON c.category_key = p.category_key
GROUP BY c.name ORDER BY c.name;
-- Result for both: Office 10, Reading 60

-- SQL: expose a snowflake as a star
CREATE VIEW product_for_users AS
SELECT p.product_key, p.name, c.name AS category
FROM snow_product AS p
JOIN category AS c ON c.category_key = p.category_key;
SELECT * FROM product_for_users ORDER BY product_key;
-- Result: users get one simple product table.
