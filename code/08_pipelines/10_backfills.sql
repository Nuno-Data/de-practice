-- Backfills

-- SQL: track restartable chunks
CREATE TABLE backfill_chunks (start_day TEXT PRIMARY KEY, end_day TEXT, status TEXT);
INSERT INTO backfill_chunks VALUES ('2026-01-01', '2026-01-05', 'done'), ('2026-01-05', '2026-01-09', 'failed'), ('2026-01-09', '2026-01-11', 'ready');
SELECT start_day, end_day FROM backfill_chunks WHERE status <> 'done' ORDER BY start_day;
-- Result: the failed and ready chunks remain.

-- SQL: compare a shadow result
CREATE TABLE current_sales (day TEXT PRIMARY KEY, total REAL);
CREATE TABLE rebuilt_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO current_sales VALUES ('2026-01-01', 10), ('2026-01-02', 20);
INSERT INTO rebuilt_sales VALUES ('2026-01-01', 10), ('2026-01-02', 25);
SELECT c.day, c.total AS old_total, r.total AS new_total
FROM current_sales AS c JOIN rebuilt_sales AS r ON r.day = c.day
WHERE c.total <> r.total;
-- Result: January 2 changes from 20 to 25.
