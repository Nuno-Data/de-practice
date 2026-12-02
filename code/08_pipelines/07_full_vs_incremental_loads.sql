-- Full vs Incremental Loads

-- SQL: full replacement in a transaction
CREATE TABLE source_orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE target_orders (id INTEGER PRIMARY KEY, total REAL);
INSERT INTO source_orders VALUES (1, 20), (2, 30);
INSERT INTO target_orders VALUES (99, 1);
BEGIN;
DELETE FROM target_orders;
INSERT INTO target_orders SELECT * FROM source_orders;
COMMIT;
SELECT COUNT(*), SUM(total) FROM target_orders;
-- Result: 2 rows totaling 50

-- SQL: incremental upsert with overlap
CREATE TABLE changes (id INTEGER, city TEXT, updated_at TEXT);
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO customers VALUES (1, 'Porto', '2026-01-02');
INSERT INTO changes VALUES (1, 'Lisbon', '2026-01-03'), (2, 'Faro', '2026-01-02');
INSERT INTO customers
SELECT id, city, updated_at FROM changes
WHERE updated_at >= DATE('2026-01-02', '-1 day')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT id, city FROM customers ORDER BY id;
-- Result: 1 Lisbon, 2 Faro

-- SQL: replace one partition
CREATE TABLE daily_sales (day TEXT, store_id INTEGER, total REAL, PRIMARY KEY (day, store_id));
INSERT INTO daily_sales VALUES ('2026-01-01', 1, 10), ('2026-01-02', 1, 99);
BEGIN;
DELETE FROM daily_sales WHERE day = '2026-01-02';
INSERT INTO daily_sales VALUES ('2026-01-02', 1, 20);
COMMIT;
SELECT day, total FROM daily_sales ORDER BY day;
-- Result: 10 for January 1, and 20 for January 2

-- SQL: find deletes with a complete snapshot
CREATE TABLE snapshot_ids (id INTEGER PRIMARY KEY);
INSERT INTO snapshot_ids VALUES (2);
SELECT c.id AS deleted_id FROM customers AS c
WHERE NOT EXISTS (SELECT 1 FROM snapshot_ids AS s WHERE s.id = c.id);
-- Result: 1. Never infer deletes from a partial extract.
