-- Cloud SQL, AlloyDB and Spanner

-- SQL: transaction rule in DuckDB
CREATE TABLE inventory (product_id INTEGER, stock INTEGER CHECK (stock >= 0));
INSERT INTO inventory VALUES (1, 10);
BEGIN;
UPDATE inventory SET stock = stock - 3 WHERE product_id = 1 AND stock >= 3;
COMMIT;
SELECT stock FROM inventory;
-- Result: 7
