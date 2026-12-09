-- Auto Loader

-- Watch rescued data
CREATE OR REPLACE TABLE bronze AS SELECT * FROM (VALUES
    (DATE '2026-01-01', NULL), (DATE '2026-01-01', NULL), (DATE '2026-01-02', '{"amnt": 5}'), (DATE '2026-01-02', NULL)
) AS t(day, rescued);
SELECT day, ROUND(AVG(CASE WHEN rescued IS NOT NULL THEN 1 ELSE 0 END), 2) AS rescued_share FROM bronze GROUP BY day ORDER BY day;
-- Result: 0.0 on the first day and 0.5 on the second, which needs an alert.
