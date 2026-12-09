-- Reducing Warehouse and Compute Costs

-- SQL: top expensive queries
CREATE TABLE jobs AS SELECT * FROM (VALUES ('daily_sales', 120, 0.9), ('ad_hoc_dana', 3, 8.2), ('dashboard_refresh', 2880, 0.05), ('ml_features', 30, 2.0)) AS t(query, runs_month, tb_scanned);
SELECT query, runs_month * tb_scanned AS tb_month FROM jobs ORDER BY tb_month DESC LIMIT 2;
-- Result: dashboard_refresh 144.0, daily_sales 108.0. A small query run every 15 minutes costs more than the big daily job.
