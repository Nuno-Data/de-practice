-- Filtering and Sorting

-- Combine filters
CREATE TABLE orders (order_id INTEGER, city TEXT, total REAL, ordered_at TEXT);
INSERT INTO orders VALUES
    (1, 'Porto', 50, '2026-01-01 10:00'), (2, 'Lisbon', 80, '2026-01-31 23:30'),
    (3, 'Porto', 80, '2026-02-01 00:00'), (4, NULL, 20, '2026-01-15 09:00');

SELECT order_id FROM orders
WHERE (city = 'Porto' OR city = 'Lisbon') AND total >= 60
ORDER BY order_id;
-- Result: 2, 3

-- Filter a whole month safely
SELECT order_id FROM orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-02-01'
ORDER BY order_id;
-- Result: 1, 2, 4

-- Sort with a tie-breaker and explicit null placement
SELECT order_id, city, total FROM orders
ORDER BY CASE WHEN city IS NULL THEN 1 ELSE 0 END, total DESC, order_id;
-- Result order: 2, 3, 1, 4

-- Search for a literal percent sign
CREATE TABLE offers (label TEXT);
INSERT INTO offers VALUES ('10% off'), ('100 items');
SELECT label FROM offers WHERE label LIKE '%!%%' ESCAPE '!';
-- Result: 10% off

-- Keyset pagination
SELECT order_id, total FROM orders
WHERE total < 80 OR (total = 80 AND order_id > 2)
ORDER BY total DESC, order_id
LIMIT 2;
-- Result: orders 3 and 1, the rows after (80, 2)
