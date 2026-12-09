-- Filtering and Sorting

-- The month-end bug
CREATE TABLE orders AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-01-31 00:00:00'), (2, TIMESTAMP '2026-01-31 18:00:00'), (3, TIMESTAMP '2026-02-01 00:00:00')) AS t(id, ordered_at);

SELECT COUNT(*) FROM orders WHERE ordered_at BETWEEN '2026-01-01' AND '2026-01-31';

SELECT COUNT(*) FROM orders WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-02-01';
-- Result: 1, then 2. The first query loses the evening order.
