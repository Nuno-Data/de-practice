-- Isolation Levels and Locking

-- Optimistic locking with a version
CREATE TABLE products (id INTEGER PRIMARY KEY, stock INTEGER, version INTEGER);
INSERT INTO products VALUES (1, 10, 1);
UPDATE products SET stock = 9, version = 2 WHERE id = 1 AND version = 1;
UPDATE products SET stock = 8, version = 2 WHERE id = 1 AND version = 1;
SELECT stock, version FROM products;
-- Result: 9, 2. The second stale update changes nothing.

-- Avoid a lost update with one conditional statement
UPDATE products SET stock = stock - 1 WHERE id = 1 AND stock >= 1 RETURNING stock;
-- Result: 8
