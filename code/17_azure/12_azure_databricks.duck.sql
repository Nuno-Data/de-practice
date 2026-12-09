-- Azure Databricks

-- SQL: grants follow the hierarchy (simulation)
CREATE TABLE grants AS SELECT * FROM (VALUES ('analysts', 'USE CATALOG', 'prod'), ('analysts', 'USE SCHEMA', 'prod.gold'), ('analysts', 'SELECT', 'prod.gold.sales'), ('interns', 'SELECT', 'prod.gold.sales')) AS t(who, privilege, object);
SELECT who FROM grants GROUP BY who HAVING COUNT(DISTINCT privilege) = 3;
-- Result: analysts. SELECT alone is not enough.
