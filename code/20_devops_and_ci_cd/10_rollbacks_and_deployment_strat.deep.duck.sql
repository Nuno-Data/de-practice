-- Rollbacks and Deployment Strategies

-- Restore a table version after a bad write (simulated time travel)
CREATE TABLE sales_history AS SELECT * FROM (VALUES (1, 'PT', 100), (1, 'ES', 80), (2, 'PT', 100), (2, 'ES', 80), (3, 'PT', 0), (3, 'ES', 0)) AS t(version, country, revenue);
CREATE TABLE sales AS SELECT country, revenue FROM sales_history WHERE version = (SELECT MAX(version) FROM sales_history WHERE version < 3);
SELECT SUM(revenue) FROM sales;
-- Result: 180. Version 3 was written by the bad release, so the table is restored from version 2, like Delta RESTORE or an Iceberg rollback.
