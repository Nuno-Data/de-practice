-- Glue

-- SQL: quality result
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 20), (2, -5), (2, 30)) AS t(id, total);
SELECT COUNT(*) = COUNT(DISTINCT id) AS unique_ids, MIN(total) >= 0 AS valid_totals FROM orders;
-- Result: false, false
