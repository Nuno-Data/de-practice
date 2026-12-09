-- Retention and Deletion

-- SQL: delete expired partitions by schedule
CREATE TABLE events AS SELECT DATE '2026-12-04' - CAST(i * 30 AS INTEGER) AS day, i AS id FROM range(30) t(i);
CREATE TABLE schedule AS SELECT 'events' AS tbl, 365 AS keep_days;
DELETE FROM events WHERE day < DATE '2026-12-04' - (SELECT keep_days FROM schedule WHERE tbl = 'events');
SELECT COUNT(*) AS kept, MIN(day) AS oldest FROM events;
-- Result: 13 rows kept, oldest 2025-12-09
