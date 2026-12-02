-- Materialized Views and Caching

-- SQL: create a summary table
CREATE TABLE sales AS SELECT * FROM (VALUES
    (DATE '2026-01-01', 'Porto', 20), (DATE '2026-01-01', 'Lisbon', 30)
) AS t(day, city, amount);
CREATE TABLE daily_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
SELECT * FROM daily_summary;
-- Result: January 1 has 50.

-- SQL: show staleness and refresh
INSERT INTO sales VALUES (DATE '2026-01-01', 'Porto', 10);
SELECT (SELECT SUM(amount) FROM sales) AS source, (SELECT SUM(revenue) FROM daily_summary) AS summary;
CREATE OR REPLACE TABLE daily_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
SELECT (SELECT SUM(amount) FROM sales) = (SELECT SUM(revenue) FROM daily_summary) AS current;
-- Result: 60 and 50 before refresh, then true

-- SQL: compare a live view
CREATE VIEW live_summary AS SELECT day, SUM(amount) AS revenue FROM sales GROUP BY day;
INSERT INTO sales VALUES (DATE '2026-01-02', 'Porto', 5);
SELECT COUNT(*) FROM live_summary;
SELECT COUNT(*) FROM daily_summary;
-- Result: 2 in the live view, and 1 in the stored summary
