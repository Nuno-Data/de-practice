-- GCP Overview: Projects, Regions, Billing

-- SQL: summarize invented billing
CREATE TABLE billing AS SELECT * FROM (VALUES ('sales', 'BigQuery', 20), ('sales', 'Storage', 5), (NULL, 'BigQuery', 10)) AS t(team, service, cost);
SELECT COALESCE(team, 'unlabeled') AS team, SUM(cost) AS cost FROM billing GROUP BY 1 ORDER BY 1;
-- Result: sales 25, unlabeled 10
