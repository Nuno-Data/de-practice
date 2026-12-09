-- Freshness, Volume and Completeness Checks

-- SQL: freshness
CREATE TABLE events AS SELECT * FROM (VALUES (TIMESTAMP '2026-12-04 05:10'), (TIMESTAMP '2026-12-04 06:40')) AS t(loaded_at);
SELECT date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-12-04 09:00') AS age_min, date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-12-04 09:00') > 120 AS stale FROM events;
-- Result: age 140 minutes, stale true

-- SQL: volume compared with history
CREATE TABLE daily AS SELECT * FROM (VALUES ('2026-11-27', 1000), ('2026-11-28', 980), ('2026-11-29', 1020), ('2026-11-30', 990), ('2026-12-01', 1010), ('2026-12-02', 1005), ('2026-12-03', 410)) AS t(day, n);
SELECT n, (SELECT AVG(n) FROM daily WHERE day < '2026-12-03') AS avg_before, n < 0.5 * (SELECT AVG(n) FROM daily WHERE day < '2026-12-03') AS alert FROM daily WHERE day = '2026-12-03';
-- Result: 410 rows, average before 1000.83, alert true

-- SQL: missing partitions
CREATE TABLE loaded AS SELECT * FROM (VALUES (DATE '2026-12-01'), (DATE '2026-12-02'), (DATE '2026-12-04')) AS t(day);
SELECT CAST(d AS DATE) AS missing FROM generate_series(DATE '2026-12-01', DATE '2026-12-04', INTERVAL 1 DAY) AS g(d) WHERE CAST(d AS DATE) NOT IN (SELECT day FROM loaded);
-- Result: 2026-12-03
