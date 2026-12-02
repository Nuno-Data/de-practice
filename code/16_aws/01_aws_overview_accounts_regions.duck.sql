-- AWS Overview: Accounts, Regions, Billing

-- SQL: attribute invented cost
CREATE TABLE costs AS SELECT * FROM (VALUES ('sales', 'Redshift', 40), ('sales', 'S3', 5), (NULL, 'Glue', 10)) AS t(team, service, cost);
SELECT COALESCE(team, 'untagged') AS team, SUM(cost) AS cost FROM costs GROUP BY 1 ORDER BY 1;
-- Result: sales 45, untagged 10
