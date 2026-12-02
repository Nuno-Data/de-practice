-- MERGE and Upserts

-- Basic upsert (SQLite and PostgreSQL)
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO customers VALUES (1, 'Porto', '2026-01-01');
INSERT INTO customers VALUES (1, 'Lisbon', '2026-02-01')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at;
SELECT * FROM customers;
-- Result: customer 1 is now in Lisbon.

-- Ignore stale updates
INSERT INTO customers VALUES (1, 'Braga', '2026-01-15')
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT city FROM customers WHERE id = 1;
-- Result: Lisbon

-- Deduplicate, then upsert
CREATE TABLE staged (id INTEGER, city TEXT, updated_at TEXT);
INSERT INTO staged VALUES (2, 'Faro', '2026-01-01'), (2, 'Coimbra', '2026-02-01'), (3, 'Braga', '2026-01-01');
INSERT INTO customers (id, city, updated_at)
SELECT id, city, updated_at FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) AS rn FROM staged
) AS x WHERE rn = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
WHERE excluded.updated_at > customers.updated_at;
SELECT id, city FROM customers ORDER BY id;
-- Result: Lisbon, Coimbra, Braga

-- Update and insert in one transaction
CREATE TABLE changes (id INTEGER PRIMARY KEY, city TEXT, updated_at TEXT);
INSERT INTO changes VALUES (1, 'Evora', '2026-03-01'), (4, 'Aveiro', '2026-03-01');
BEGIN;
UPDATE customers
SET city = (SELECT city FROM changes WHERE changes.id = customers.id),
    updated_at = (SELECT updated_at FROM changes WHERE changes.id = customers.id)
WHERE EXISTS (SELECT 1 FROM changes WHERE changes.id = customers.id AND changes.updated_at > customers.updated_at);
INSERT INTO customers
SELECT * FROM changes WHERE NOT EXISTS (SELECT 1 FROM customers WHERE customers.id = changes.id);
COMMIT;
SELECT id, city FROM customers ORDER BY id;
-- Result: customer 1 is in Evora, and customer 4 is added in Aveiro.
