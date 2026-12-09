-- BigQuery Optimization and Cost

-- Latest row with less memory
CREATE OR REPLACE TABLE ev AS SELECT * FROM (VALUES (1, 1, 'a'), (1, 3, 'c'), (2, 2, 'b')) AS t(id, v, val);
SELECT id, ARG_MAX(val, v) AS latest FROM ev GROUP BY id ORDER BY id;
-- Result: 1 c, 2 b. In BigQuery the same idea is ARRAY_AGG(val ORDER BY v DESC LIMIT 1)[OFFSET(0)] or MAX_BY.
