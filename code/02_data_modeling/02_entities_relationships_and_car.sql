-- Entities, Relationships and Cardinality

-- SQL: many-to-many through order items
CREATE TABLE orders (order_id INTEGER PRIMARY KEY);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders (order_id),
    product_id INTEGER NOT NULL REFERENCES products (product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, product_id)
);
INSERT INTO orders VALUES (10), (11);
INSERT INTO products VALUES (1, 'Book'), (2, 'Pen');
INSERT INTO order_items VALUES (10, 1, 1), (10, 2, 3), (11, 2, 2);

SELECT p.name, COUNT(*) AS orders, SUM(i.quantity) AS units
FROM products AS p
JOIN order_items AS i ON i.product_id = p.product_id
GROUP BY p.product_id, p.name
ORDER BY p.name;
-- Result: Book 1 order and 1 unit. Pen 2 orders and 5 units.

-- SQL: one-to-one
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY);
CREATE TABLE loyalty_accounts (
    account_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL UNIQUE REFERENCES customers (customer_id)
);


-- SQL: find relationships that break the expected cardinality
CREATE TABLE staged_accounts (account_id INTEGER, customer_id INTEGER);
INSERT INTO staged_accounts VALUES (1, 7), (2, 7), (3, 8);

SELECT customer_id, COUNT(*) AS accounts
FROM staged_accounts
GROUP BY customer_id
HAVING COUNT(*) > 1;
-- Result: customer 7 has two accounts.
