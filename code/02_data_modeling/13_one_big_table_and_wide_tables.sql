-- One Big Table and Wide Tables

-- SQL: build a wide sales table
CREATE TABLE fact_sales (order_id INTEGER, line_number INTEGER, product_id INTEGER, customer_id INTEGER, amount REAL);
CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, product TEXT, category TEXT);
CREATE TABLE dim_customer (customer_id INTEGER PRIMARY KEY, customer TEXT, city TEXT);
INSERT INTO fact_sales VALUES (10, 1, 1, 7, 40), (10, 2, 2, 7, 10), (11, 1, 1, 8, 20);
INSERT INTO dim_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO dim_customer VALUES (7, 'Ana', 'Porto'), (8, 'Rui', 'Lisbon');

CREATE TABLE obt_sales AS
SELECT f.order_id, f.line_number, f.amount, p.product, p.category, c.customer, c.city
FROM fact_sales AS f
LEFT JOIN dim_product AS p ON p.product_id = f.product_id
LEFT JOIN dim_customer AS c ON c.customer_id = f.customer_id;

SELECT city, category, SUM(amount) AS sales
FROM obt_sales GROUP BY city, category ORDER BY city, category;
-- Result: Lisbon Reading 20, Porto Office 10, Porto Reading 40

-- SQL: check that joins did not multiply rows
SELECT (SELECT COUNT(*) FROM fact_sales) AS source_rows,
       (SELECT COUNT(*) FROM obt_sales) AS wide_rows,
       (SELECT SUM(amount) FROM fact_sales) AS source_total,
       (SELECT SUM(amount) FROM obt_sales) AS wide_total;
-- Result: 3 rows and a total of 70 on both sides

-- SQL: make a customer feature table
SELECT customer,
       COUNT(DISTINCT order_id) AS orders,
       SUM(amount) AS revenue,
       SUM(CASE WHEN category = 'Reading' THEN amount ELSE 0 END) AS reading_revenue
FROM obt_sales
GROUP BY customer ORDER BY customer;
-- Result: Ana has 1 order, 50 revenue and 40 reading revenue. Rui has 1, 20 and 20.
