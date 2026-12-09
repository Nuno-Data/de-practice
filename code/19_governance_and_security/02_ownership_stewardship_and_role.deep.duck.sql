-- Ownership, Stewardship and Roles

-- Assets with no activity to retire
CREATE TABLE usage AS SELECT * FROM (VALUES ('fct_sales', DATE '2026-12-03'), ('old_report', DATE '2025-06-01'), ('dim_store', DATE '2026-11-20')) AS t(asset, last_query);
SELECT asset FROM usage WHERE last_query < DATE '2026-12-04' - INTERVAL 180 DAY;
-- Result: old_report. The owner decides to archive it, which saves cost and reduces risk.
