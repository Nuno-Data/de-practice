-- Privacy and GDPR

-- SQL: find all data of one person (access request)
CREATE TABLE customers AS SELECT * FROM (VALUES (7, 'ana@example.com'), (8, 'rui@example.com')) AS t(id, email);
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 7, 30.0), (2, 8, 15.0), (3, 7, 12.0)) AS t(id, customer_id, total);
SELECT 'orders' AS source, COUNT(*) AS rows FROM orders WHERE customer_id = 7 UNION ALL SELECT 'customers', COUNT(*) FROM customers WHERE id = 7;
-- Result: orders 2, customers 1
