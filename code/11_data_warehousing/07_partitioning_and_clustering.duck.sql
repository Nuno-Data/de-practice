-- Partitioning and Clustering

-- SQL: check candidate partition sizes
CREATE TABLE events AS
SELECT range AS id, DATE '2026-01-01' + CAST(range % 4 AS INTEGER) AS day FROM range(100);
SELECT day, COUNT(*) AS row_count FROM events GROUP BY day ORDER BY day;
-- Result: four dates with 25 rows each
