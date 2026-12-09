-- Data Quality Dimensions

-- SQL: score several dimensions
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'ana@example.com', 'PT'), (2, NULL, 'PT'), (2, 'rui@example', 'XX'), (4, 'eva@example.com', 'ES')) AS t(id, email, country);
SELECT ROUND(COUNT(email) * 100.0 / COUNT(*), 1) AS completeness, ROUND(COUNT(DISTINCT id) * 100.0 / COUNT(*), 1) AS uniqueness, ROUND(AVG(CASE WHEN regexp_full_match(email, '[^@ ]+@[^@ ]+\.[a-z]+') THEN 100.0 ELSE 0 END), 1) AS valid_email, ROUND(AVG(CASE WHEN country IN ('PT', 'ES', 'FR') THEN 100.0 ELSE 0 END), 1) AS valid_country FROM customers;
-- Result: completeness 75.0, uniqueness 75.0, valid_email 50.0, valid_country 75.0. The null email counts as invalid here.

-- SQL: integrity (orphans)
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1), (11, 3), (12, 4)) AS t(order_id, customer_id);
SELECT o.order_id FROM orders o LEFT JOIN customers c ON o.customer_id = c.id WHERE c.id IS NULL;
-- Result: order 11 points to a missing customer
