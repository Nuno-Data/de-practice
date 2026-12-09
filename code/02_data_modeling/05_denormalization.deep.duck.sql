-- Denormalization

-- Copy versus snapshot
CREATE TABLE customers AS SELECT 1 AS id, 'Porto' AS city;
CREATE TABLE orders AS SELECT 10 AS order_id, 1 AS customer_id, 'Porto' AS city_at_order;
UPDATE customers SET city = 'Lisbon' WHERE id = 1;

SELECT o.city_at_order, c.city AS current_city, o.city_at_order IS DISTINCT FROM c.city AS differs
FROM orders AS o JOIN customers AS c ON c.id = o.customer_id;
-- Result: Porto, Lisbon, true. As a snapshot this is correct. As a copy it is a bug. The name makes the intention clear.
