-- RDS and Aurora

-- SQL: protected inventory update
CREATE TABLE inventory (id INTEGER, stock INTEGER CHECK (stock >= 0));
INSERT INTO inventory VALUES (1, 5);
UPDATE inventory SET stock = stock - 2 WHERE id = 1 AND stock >= 2;
SELECT stock FROM inventory;
-- Result: 3
