-- CI-CD for Data Pipelines and Schema Changes

-- Incremental logic change affects only new rows
CREATE TABLE fct AS SELECT * FROM (VALUES (DATE '2026-12-01', 100.0, 100.0), (DATE '2026-12-02', 200.0, 200.0)) AS t(day, gross, revenue);
INSERT INTO fct SELECT DATE '2026-12-03', 123.0, 123.0 / 1.23;
SELECT day, revenue FROM fct ORDER BY day;
-- Result: 100.0, 200.0, 100.0. The new net-of-tax logic applies only from 3 December: history needs a backfill or the trend is wrong.
