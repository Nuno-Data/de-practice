-- Schema Evolution

-- SQL: expand and contract
CREATE TABLE customers (id INTEGER PRIMARY KEY, full_name TEXT);
INSERT INTO customers VALUES (1, 'Ana Silva');
ALTER TABLE customers ADD COLUMN display_name TEXT;
UPDATE customers SET display_name = full_name WHERE display_name IS NULL;
CREATE VIEW customers_v1 AS SELECT id, full_name FROM customers;
CREATE VIEW customers_v2 AS SELECT id, display_name FROM customers;
SELECT v1.full_name, v2.display_name FROM customers_v1 AS v1 JOIN customers_v2 AS v2 ON v2.id = v1.id;
-- Result: both versions show Ana Silva. Remove the old field only after users move.
