-- Scheduling, Intervals and Time Zones

-- SQL: select the interval, not the current time
CREATE TABLE orders (id INTEGER, ordered_at TEXT);
INSERT INTO orders VALUES (1, '2026-01-01 23:59:59'), (2, '2026-01-02 00:00:00');
SELECT id FROM orders WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-01-02';
-- Result: 1
