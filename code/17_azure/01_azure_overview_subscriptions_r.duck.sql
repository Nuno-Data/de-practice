-- Azure Overview: Subscriptions, Resource Groups, Billing

-- SQL: cost with missing tags
CREATE TABLE costs AS SELECT * FROM (VALUES ('rg-lake', 'sales', 120), ('rg-dw', 'sales', 300), ('rg-test', NULL, 80)) AS t(rg, team, cost);
SELECT COALESCE(team, 'untagged') AS team, SUM(cost) AS cost FROM costs GROUP BY 1 ORDER BY 2 DESC;
-- Result: sales 420, untagged 80
