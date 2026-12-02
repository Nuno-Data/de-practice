-- BigQuery Optimization and Cost

-- SQL: find expensive invented queries
CREATE TABLE jobs AS SELECT * FROM (VALUES ('daily', 2.0, 30), ('dashboard', 0.1, 200), ('explore', 5.0, 2)) AS t(name, tib_each, runs);
SELECT name, ROUND(tib_each * runs, 1) AS total_tib FROM jobs ORDER BY total_tib DESC;
-- Result: daily 60.0, dashboard 20.0, explore 10.0
