-- Cloud Cost Basics and FinOps

-- SQL: cost per team from a billing export
CREATE TABLE billing AS SELECT * FROM (VALUES ('analytics', 'warehouse', 4200.0), ('analytics', 'storage', 300.0), ('ml', 'compute', 2600.0), (NULL, 'compute', 900.0)) AS t(team, service, usd);
SELECT coalesce(team, 'untagged') AS team, sum(usd) AS usd FROM billing GROUP BY ALL ORDER BY usd DESC;
-- Result: analytics 4500, ml 2600, untagged 900. Untagged spend is the first thing to fix, because nobody owns it.
