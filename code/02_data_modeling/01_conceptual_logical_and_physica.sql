-- Conceptual, Logical and Physical Models

-- Physical SQL
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (customer_id),
    ordered_at TIMESTAMP NOT NULL
);
CREATE INDEX ix_orders_customer ON orders (customer_id, ordered_at);


-- Test the model with a real question
INSERT INTO customers VALUES (1, 'ana@example.com', 'Ana'), (2, 'rui@example.com', 'Rui');
INSERT INTO orders VALUES (10, 1, '2026-01-01 10:00:00'), (11, 1, '2026-01-05 11:00:00');

SELECT c.name, COUNT(o.order_id) AS orders
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY c.name;
-- Result: Ana 2, Rui 0
