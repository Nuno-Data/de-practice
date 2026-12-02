-- Retries, Catchup and Backfills

-- SQL: choose which runs to reprocess
CREATE TABLE runs (day TEXT PRIMARY KEY, status TEXT);
INSERT INTO runs VALUES ('2026-01-01', 'success'), ('2026-01-02', 'failed'), ('2026-01-03', 'missing');
SELECT day FROM runs WHERE status IN ('failed', 'missing') ORDER BY day;
-- Result: January 2 and 3
