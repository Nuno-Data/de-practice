-- Redshift Optimization and Cost

-- SQL: compare daily work
CREATE TABLE jobs AS SELECT * FROM (VALUES ('report', 30, 20), ('dashboard', 2, 500), ('backfill', 600, 1)) AS t(name, seconds_each, runs);
SELECT name, seconds_each * runs AS total_seconds FROM jobs ORDER BY total_seconds DESC;
-- Result: dashboard 1000, report 600, backfill 600. Order of the last two may vary.
