-- Databricks SQL

-- Where did the time go?
CREATE OR REPLACE TABLE q AS SELECT * FROM (VALUES ('a', 40, 3, 1), ('b', 1, 55, 1), ('c', 1, 4, 60)) AS t(query, wait_s, exec_s, fetch_s);
SELECT query, CASE GREATEST(wait_s, exec_s, fetch_s) WHEN wait_s THEN 'add clusters' WHEN exec_s THEN 'tune or larger size' ELSE 'return fewer rows' END AS action
FROM q ORDER BY query;
-- Result: a add clusters, b tune or larger size, c return fewer rows
