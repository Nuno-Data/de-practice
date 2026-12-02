-- Joins

-- Inner and left joins
CREATE TABLE customers (customer_id INTEGER, name TEXT);
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, total REAL);
INSERT INTO customers VALUES (1, 'Ana'), (2, 'Rui'), (3, 'Eva');
INSERT INTO orders VALUES (10, 1, 50), (11, 1, 30), (12, 2, 20), (13, 99, 5);

SELECT c.name, o.order_id
FROM customers AS c INNER JOIN orders AS o ON o.customer_id = c.customer_id
ORDER BY o.order_id;

SELECT c.name, o.order_id
FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.customer_id
ORDER BY c.name, o.order_id;
-- Result: the left join also keeps Eva with a null order.

-- Anti join: customers without orders
SELECT c.name FROM customers AS c
WHERE NOT EXISTS (SELECT 1 FROM orders AS o WHERE o.customer_id = c.customer_id);
-- Result: Eva

-- Full join: reconcile both sides
SELECT c.customer_id AS customer, o.order_id
FROM customers AS c FULL OUTER JOIN orders AS o ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL OR o.order_id IS NULL
ORDER BY o.order_id;
-- Result: customer 3 has no order, and order 13 has no customer.

-- Keep a left join by filtering in ON
SELECT c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id AND o.total >= 40
ORDER BY c.name;
-- Result: Ana has 10, while Eva and Rui remain with null.

-- Avoid multiplication by aggregating first
CREATE TABLE payments (customer_id INTEGER, amount REAL);
INSERT INTO payments VALUES (1, 40), (1, 40);
WITH o AS (SELECT customer_id, SUM(total) AS ordered FROM orders GROUP BY customer_id),
     p AS (SELECT customer_id, SUM(amount) AS paid FROM payments GROUP BY customer_id)
SELECT c.name, o.ordered, p.paid
FROM customers AS c
LEFT JOIN o ON o.customer_id = c.customer_id
LEFT JOIN p ON p.customer_id = c.customer_id
WHERE c.customer_id = 1;
-- Result: Ana ordered 80 and paid 80.

-- Self join: employee and manager
CREATE TABLE employees (id INTEGER, name TEXT, manager_id INTEGER);
INSERT INTO employees VALUES (1, 'Mia', NULL), (2, 'Leo', 1);
SELECT e.name, m.name AS manager
FROM employees AS e LEFT JOIN employees AS m ON m.id = e.manager_id ORDER BY e.id;
-- Result: Mia has no manager, and Leo reports to Mia.
