-- GCP Overview: Projects, Regions, Billing

-- Untagged spending from a billing export
CREATE OR REPLACE TABLE billing AS SELECT * FROM (VALUES ('bq', 'sales', 120), ('storage', NULL, 60), ('bq', 'ml', 80), ('vm', NULL, 140)) AS t(service, team, eur);
SELECT ROUND(100.0 * SUM(eur) FILTER (WHERE team IS NULL) / SUM(eur), 1) AS unlabelled_pct FROM billing;
-- Result: 50.0 percent has no owner
