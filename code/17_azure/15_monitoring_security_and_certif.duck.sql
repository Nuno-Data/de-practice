-- Monitoring, Security and Certification

-- SQL: late or failed pipelines
CREATE TABLE runs AS SELECT * FROM (VALUES ('orders', 'Succeeded', 20, 30), ('stock', 'Succeeded', 75, 60), ('prices', 'Failed', 5, 30)) AS t(name, status, age_min, limit_min);
SELECT name FROM runs WHERE status <> 'Succeeded' OR age_min > limit_min ORDER BY name;
-- Result: prices and stock
