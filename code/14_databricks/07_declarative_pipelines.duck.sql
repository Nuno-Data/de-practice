-- Declarative Pipelines

-- SQL: declarative result in DuckDB
CREATE TABLE bronze AS SELECT * FROM (VALUES (1, 20), (2, -1), (3, 30)) AS t(id, total);
CREATE VIEW silver AS SELECT * FROM bronze WHERE total >= 0;
CREATE VIEW gold AS SELECT SUM(total) AS revenue FROM silver;
SELECT * FROM gold;
-- Result: 50
