-- Normalization: 1NF to BCNF

-- SQL: normalized tables
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers (customer_id)
);
CREATE TABLE order_items (
    order_id INTEGER REFERENCES orders (order_id),
    product_id INTEGER REFERENCES products (product_id),
    quantity INTEGER,
    PRIMARY KEY (order_id, product_id)
);


-- SQL: update a city in one place
INSERT INTO customers VALUES (1, 'Porto');
INSERT INTO orders VALUES (10, 1), (11, 1);
UPDATE customers SET city = 'Lisbon' WHERE customer_id = 1;
SELECT o.order_id, c.city
FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
ORDER BY o.order_id;
-- Result: both orders show Lisbon. If orders need the delivery city at that time, store it as a separate order fact.

-- SQL: detect a broken dependency
CREATE TABLE wide_orders (order_id INTEGER, product_id INTEGER, product_name TEXT);
INSERT INTO wide_orders VALUES (10, 1, 'Book'), (11, 1, 'Books'), (12, 2, 'Pen');
SELECT product_id, COUNT(DISTINCT product_name) AS names
FROM wide_orders GROUP BY product_id
HAVING COUNT(DISTINCT product_name) > 1;
-- Result: product 1 has two names.
