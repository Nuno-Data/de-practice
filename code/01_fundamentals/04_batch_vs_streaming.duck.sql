-- Batch vs Streaming

-- Event time and processing time
WITH e(event_at, arrived_at, total) AS (VALUES
  (TIMESTAMP '2026-01-01 09:10', TIMESTAMP '2026-01-01 09:10', 10),
  (TIMESTAMP '2026-01-01 09:50', TIMESTAMP '2026-01-01 12:05', 20),
  (TIMESTAMP '2026-01-01 12:01', TIMESTAMP '2026-01-01 12:01', 5))
SELECT 'event' AS clock, hour(event_at) AS h, SUM(total) AS total FROM e GROUP BY ALL
UNION ALL
SELECT 'arrival', hour(arrived_at), SUM(total) FROM e GROUP BY ALL
ORDER BY clock, h;
-- Result: By arrival: 9 has 10 and 12 has 25. By event: 9 has 30 and 12 has 5.
