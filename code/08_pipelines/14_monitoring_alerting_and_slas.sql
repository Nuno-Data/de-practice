-- Monitoring, Alerting and SLAs

-- SQL: check freshness
CREATE TABLE dataset_status (dataset TEXT, latest_at TEXT, limit_minutes INTEGER);
INSERT INTO dataset_status VALUES ('orders', '2026-01-01 08:30:00', 60), ('customers', '2026-01-01 06:00:00', 120);
SELECT dataset,
    CAST(ROUND((JULIANDAY('2026-01-01 09:00:00') - JULIANDAY(latest_at)) * 1440) AS INTEGER) AS age_minutes,
    ROUND((JULIANDAY('2026-01-01 09:00:00') - JULIANDAY(latest_at)) * 1440) <= limit_minutes AS fresh
FROM dataset_status ORDER BY dataset;
-- Result: customers is 180 minutes old and stale. orders is 30 minutes old and fresh.

-- SQL: calculate reliability
CREATE TABLE runs (run_id INTEGER, on_time INTEGER, correct INTEGER);
INSERT INTO runs VALUES (1, 1, 1), (2, 1, 1), (3, 0, 1), (4, 1, 0);
SELECT 100.0 * SUM(CASE WHEN on_time = 1 AND correct = 1 THEN 1 ELSE 0 END) / COUNT(*) AS sli FROM runs;
-- Result: 50.0
