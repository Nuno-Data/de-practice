-- Windowing: Tumbling, Sliding, Session

-- SQL: tumbling five-minute totals
CREATE TABLE sales (sold_at TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-01 10:01:00', 10), ('2026-01-01 10:04:00', 20), ('2026-01-01 10:07:00', 5);
SELECT STRFTIME('%H:%M', CAST(STRFTIME('%s', sold_at) AS INTEGER) / 300 * 300, 'unixepoch') AS start, SUM(amount)
FROM sales GROUP BY start ORDER BY start;
-- Result: 10:00 is 30, and 10:05 is 5.
