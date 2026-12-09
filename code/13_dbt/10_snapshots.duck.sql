-- Snapshots

-- Join to the version valid at the event
CREATE OR REPLACE TABLE hist AS SELECT * FROM (VALUES
    (1, 'Porto', DATE '2026-01-01', DATE '2026-02-01'), (1, 'Lisbon', DATE '2026-02-01', NULL)
) AS t(customer_id, city, valid_from, valid_to);
CREATE OR REPLACE TABLE orders AS SELECT * FROM (VALUES
    (10, 1, DATE '2026-01-31'), (11, 1, DATE '2026-02-01'), (12, 1, DATE '2025-12-01')
) AS t(order_id, customer_id, day);
SELECT order_id, city FROM orders AS o
LEFT JOIN hist AS h ON h.customer_id = o.customer_id AND o.day >= h.valid_from AND (o.day < h.valid_to OR h.valid_to IS NULL)
ORDER BY order_id;
-- Result: order 10 is Porto, 11 is Lisbon, and 12 has no version because it is older than the first snapshot.
