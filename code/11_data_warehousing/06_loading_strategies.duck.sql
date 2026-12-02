-- Loading Strategies

-- SQL: staged upsert
CREATE TABLE target (id INTEGER PRIMARY KEY, city VARCHAR, version INTEGER);
CREATE TABLE staged (id INTEGER, city VARCHAR, version INTEGER);
INSERT INTO target VALUES (1, 'Porto', 1);
INSERT INTO staged VALUES (1, 'Lisbon', 2), (2, 'Faro', 1), (2, 'Braga', 2);
INSERT INTO target
SELECT * FROM staged
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version
WHERE excluded.version > target.version;
SELECT * FROM target ORDER BY id;
-- Result: 1 Lisbon, 2 Braga

-- SQL: replace one date atomically
CREATE TABLE daily_sales (day DATE, store_id INTEGER, total INTEGER);
INSERT INTO daily_sales VALUES (DATE '2026-01-01', 1, 10), (DATE '2026-01-02', 1, 99);
BEGIN;
DELETE FROM daily_sales WHERE day = DATE '2026-01-02';
INSERT INTO daily_sales VALUES (DATE '2026-01-02', 1, 20);
COMMIT;
SELECT SUM(total) FROM daily_sales;
-- Result: 30

-- SQL: MERGE
CREATE TABLE customers (id INTEGER, city VARCHAR);
CREATE TABLE changes (id INTEGER, city VARCHAR, op VARCHAR);
INSERT INTO customers VALUES (1, 'Porto'), (2, 'Faro');
INSERT INTO changes VALUES (1, 'Lisbon', 'U'), (2, NULL, 'D'), (3, 'Braga', 'I');
MERGE INTO customers AS t USING changes AS s ON t.id = s.id
WHEN MATCHED AND s.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET city = s.city
WHEN NOT MATCHED THEN INSERT (id, city) VALUES (s.id, s.city);
SELECT * FROM customers ORDER BY id;
-- Result: 1 Lisbon, 3 Braga
