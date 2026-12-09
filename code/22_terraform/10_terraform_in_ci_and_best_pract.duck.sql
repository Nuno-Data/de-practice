-- Terraform in CI and Best Practices

-- SQL: untagged resources by cost
CREATE TABLE resources AS SELECT * FROM (VALUES ('bq:analytics', 'data', 420.0), ('gcs:tmp', NULL, 95.5), ('vm:test', NULL, 310.0)) AS t(id, team, monthly_eur);
SELECT COUNT(*) AS untagged, SUM(monthly_eur) AS eur FROM resources WHERE team IS NULL;
-- Result: 2 untagged resources costing 405.5 euros a month. Policy checks in CI stop this at the source.
