-- Change Data Capture

-- Trigger-based CDC (SQLite)
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE changes (seq INTEGER PRIMARY KEY, op TEXT, customer_id INTEGER, city TEXT);
CREATE TRIGGER customer_insert AFTER INSERT ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('I', NEW.id, NEW.city);
END;
CREATE TRIGGER customer_update AFTER UPDATE ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('U', NEW.id, NEW.city);
END;
CREATE TRIGGER customer_delete AFTER DELETE ON customers BEGIN
    INSERT INTO changes (op, customer_id, city) VALUES ('D', OLD.id, OLD.city);
END;
INSERT INTO customers VALUES (1, 'Porto');
UPDATE customers SET city = 'Lisbon' WHERE id = 1;
DELETE FROM customers WHERE id = 1;
SELECT seq, op, city FROM changes ORDER BY seq;
-- Result: I Porto, U Lisbon, D Lisbon

-- SQL: keep only the final change per key
CREATE TABLE staged_changes (position INTEGER, id INTEGER, op TEXT, city TEXT);
INSERT INTO staged_changes VALUES (1, 1, 'I', 'Porto'), (2, 1, 'U', 'Lisbon'), (3, 2, 'I', 'Faro'), (4, 2, 'D', NULL);
SELECT id, op, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY position DESC) AS rn
    FROM staged_changes
) AS x WHERE rn = 1 ORDER BY id;
-- Result: 1 U Lisbon, and 2 D null
