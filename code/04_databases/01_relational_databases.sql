-- Relational Databases

-- Constraints reject invalid data
CREATE TABLE customers (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (id),
    total NUMERIC NOT NULL CHECK (total >= 0)
);
INSERT INTO customers VALUES (1, 'ana@example.com');
INSERT INTO orders VALUES (10, 1, 50);
INSERT OR IGNORE INTO customers VALUES (2, 'ana@example.com');
SELECT COUNT(*) FROM customers;
-- Result: 1. INSERT OR IGNORE is SQLite syntax that skips the duplicate email.
