-- Idempotency and Reprocessing

-- SQL: replace a date safely
CREATE TABLE daily_totals (day TEXT PRIMARY KEY, total REAL);
INSERT INTO daily_totals VALUES ('2026-01-01', 20)
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
INSERT INTO daily_totals VALUES ('2026-01-01', 20)
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_totals;
-- Result: one row with 20
