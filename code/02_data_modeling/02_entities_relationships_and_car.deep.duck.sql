-- Entities, Relationships and Cardinality

-- Profile a relationship
CREATE TABLE customers AS SELECT * FROM (VALUES (1), (2), (3)) AS t(id);
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1), (11, 1), (12, 1), (13, 2), (14, 99)) AS t(id, customer_id);

SELECT MIN(n) AS fewest, MAX(n) AS most, ROUND(AVG(n), 2) AS average
FROM (SELECT c.id, COUNT(o.id) AS n FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.id GROUP BY c.id) AS x;

SELECT COUNT(*) AS orphans FROM orders AS o WHERE NOT EXISTS (SELECT 1 FROM customers AS c WHERE c.id = o.customer_id);
-- Result: from 0 to 3 orders, 1.33 on average, and 1 orphan. The relationship is optional on the customer side and broken once on the order side.
