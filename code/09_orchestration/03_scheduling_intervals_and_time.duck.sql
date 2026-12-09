-- Scheduling, Intervals and Time Zones

-- The last second, and midnight
WITH e(t) AS (VALUES (TIMESTAMP '2026-01-01 00:00:00'), (TIMESTAMP '2026-01-01 23:59:59.500'), (TIMESTAMP '2026-01-02 00:00:00'))
SELECT COUNT(*) FILTER (t >= '2026-01-01' AND t < '2026-01-02') AS half_open,
       COUNT(*) FILTER (t BETWEEN '2026-01-01' AND '2026-01-01 23:59:59') AS last_second_lost,
       COUNT(*) FILTER (t BETWEEN '2026-01-01' AND '2026-01-02') AS midnight_included
FROM e;
-- Result: 2, 1 and 3. Only the half-open interval is right.
