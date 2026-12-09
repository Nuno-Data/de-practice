-- Slowly Changing Dimensions

-- Prove it with a late change
CREATE TABLE dim (customer_key INTEGER, customer_id INTEGER, city VARCHAR, valid_from DATE, valid_to DATE);
CREATE TABLE fact (order_id INTEGER, customer_id INTEGER, order_date DATE, customer_key INTEGER);
INSERT INTO dim VALUES (101, 7, 'Porto', DATE '2025-01-01', NULL);
INSERT INTO fact VALUES (1, 7, DATE '2026-02-01', 101), (2, 7, DATE '2026-02-20', 101);

BEGIN;
UPDATE dim SET valid_to = DATE '2026-02-15' WHERE customer_key = 101;
INSERT INTO dim VALUES (102, 7, 'Lisbon', DATE '2026-02-15', NULL);
UPDATE fact SET customer_key = 102 WHERE customer_id = 7 AND order_date >= DATE '2026-02-15';
COMMIT;

SELECT f.order_id, d.city FROM fact AS f JOIN dim AS d ON d.customer_key = f.customer_key ORDER BY f.order_id;
-- Result: order 1 stays in Porto and order 2 moves to Lisbon, because the fact was repaired too.
