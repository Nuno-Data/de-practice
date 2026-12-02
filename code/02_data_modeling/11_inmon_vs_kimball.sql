-- Inmon vs Kimball

-- SQL: an integrated layer feeding a mart
CREATE TABLE int_customer (customer_id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE int_order (order_id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
INSERT INTO int_customer VALUES (1, 'Ana', 'Porto'), (2, 'Rui', 'Lisbon');
INSERT INTO int_order VALUES (10, 1, 40), (11, 2, 20);

CREATE VIEW dim_customer AS
SELECT customer_id AS customer_key, name, city FROM int_customer;
CREATE VIEW fact_sales AS
SELECT order_id, customer_id AS customer_key, amount FROM int_order;

SELECT c.city, SUM(f.amount) AS sales
FROM fact_sales AS f JOIN dim_customer AS c ON c.customer_key = f.customer_key
GROUP BY c.city ORDER BY c.city;
-- Result: Lisbon 20, Porto 40

-- SQL: check that marts use conformed categories
CREATE TABLE sales_categories (category TEXT);
CREATE TABLE stock_categories (category TEXT);
INSERT INTO sales_categories VALUES ('Books'), ('Office');
INSERT INTO stock_categories VALUES ('Book'), ('Office');
SELECT category FROM sales_categories
EXCEPT
SELECT category FROM stock_categories;
-- Result: Books does not match the stock mart.
