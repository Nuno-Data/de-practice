-- Writing Airflow DAGs

-- SQL: make the load safe to retry
CREATE TABLE daily_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO daily_sales VALUES ('2026-01-01', 20) ON CONFLICT (day) DO UPDATE SET total = excluded.total;
INSERT INTO daily_sales VALUES ('2026-01-01', 25) ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_sales;
-- Result: one row with 25
