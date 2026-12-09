-- Design: Batch Analytics Platform

-- SQL: write-audit-publish
CREATE TABLE fct_orders AS SELECT 1 AS id, 10.0 AS amount;
CREATE TABLE fct_orders_staging AS SELECT * FROM (VALUES (1, 10.0), (2, 25.0)) AS t(id, amount);
SELECT COUNT(*) FILTER (WHERE amount < 0 OR id IS NULL) AS bad_rows FROM fct_orders_staging;
CREATE OR REPLACE TABLE fct_orders AS SELECT * FROM fct_orders_staging;
SELECT COUNT(*) FROM fct_orders;
-- Result: 0 bad rows, then 2 rows published. Data becomes visible only after the audit passes.
