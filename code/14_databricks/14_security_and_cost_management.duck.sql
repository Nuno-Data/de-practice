-- Security and Cost Management

-- SQL: summarize invented usage
CREATE TABLE usage AS SELECT * FROM (VALUES ('sales', 'jobs', 20), ('sales', 'sql', 10), ('finance', 'sql', 5)) AS t(team, workload, cost);
SELECT team, SUM(cost) AS cost FROM usage GROUP BY team ORDER BY cost DESC;
-- Result: sales 30, finance 5

-- SQL: find unattributed usage
INSERT INTO usage VALUES (NULL, 'jobs', 15);
SELECT SUM(CASE WHEN team IS NULL THEN cost ELSE 0 END) * 100.0 / SUM(cost) AS unattributed_pct FROM usage;
-- Result: 30.0
