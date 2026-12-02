-- Slowly Changing Dimensions

-- SQL: Type 1
CREATE TABLE customer_type1 (customer_id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO customer_type1 VALUES (7, 'Anna');
UPDATE customer_type1 SET name = 'Ana' WHERE customer_id = 7;
SELECT * FROM customer_type1;
-- Result: only Ana remains.

-- SQL: Type 2
CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    valid_from TEXT NOT NULL,
    valid_to TEXT,
    is_current INTEGER NOT NULL
);
INSERT INTO dim_customer VALUES (1, 7, 'Porto', '2025-01-01', NULL, 1);

BEGIN;
UPDATE dim_customer
SET valid_to = '2026-03-01', is_current = 0
WHERE customer_id = 7 AND is_current = 1 AND city <> 'Lisbon';

INSERT INTO dim_customer
SELECT 2, 7, 'Lisbon', '2026-03-01', NULL, 1
WHERE NOT EXISTS (
    SELECT 1 FROM dim_customer WHERE customer_id = 7 AND is_current = 1
);
COMMIT;

SELECT customer_key, city, valid_from, valid_to FROM dim_customer ORDER BY customer_key;
-- Result: Porto ends and Lisbon starts on March 1. Running the change again adds nothing.

-- SQL: join facts to the version valid at the time
CREATE TABLE stg_orders (order_id INTEGER, customer_id INTEGER, order_date TEXT);
INSERT INTO stg_orders VALUES (10, 7, '2026-02-28'), (11, 7, '2026-03-01');
SELECT o.order_id, d.city
FROM stg_orders AS o
JOIN dim_customer AS d
  ON d.customer_id = o.customer_id
 AND o.order_date >= d.valid_from
 AND (o.order_date < d.valid_to OR d.valid_to IS NULL)
ORDER BY o.order_id;
-- Result: order 10 uses Porto, and order 11 uses Lisbon.

-- SQL: find overlapping versions
SELECT a.customer_id, a.customer_key, b.customer_key
FROM dim_customer AS a
JOIN dim_customer AS b
  ON a.customer_id = b.customer_id AND a.customer_key < b.customer_key
 AND a.valid_from < COALESCE(b.valid_to, '9999-12-31')
 AND b.valid_from < COALESCE(a.valid_to, '9999-12-31');
-- Result: no rows, so the versions do not overlap.
