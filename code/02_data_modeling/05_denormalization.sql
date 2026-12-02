-- Denormalization

-- SQL: build a reporting table
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL);
INSERT INTO customers VALUES (1, 'Porto'), (2, 'Lisbon');
INSERT INTO orders VALUES (10, 1, 50), (11, 1, 30), (12, 2, 20);

CREATE TABLE order_report AS
SELECT o.order_id, o.total, o.customer_id, c.city
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id;

SELECT city, SUM(total) AS revenue FROM order_report GROUP BY city ORDER BY city;
-- Result: Lisbon 20, Porto 80

-- SQL: create an aggregate
CREATE TABLE customer_totals AS
SELECT customer_id, COUNT(*) AS orders, SUM(total) AS revenue
FROM orders
GROUP BY customer_id;

SELECT * FROM customer_totals ORDER BY customer_id;
-- Result: customer 1 has 2 orders and 80. Customer 2 has 1 order and 20.

-- SQL: reconcile it with the source
SELECT
    (SELECT SUM(total) FROM orders) AS source_total,
    (SELECT SUM(revenue) FROM customer_totals) AS report_total;
-- Result: both are 100.
