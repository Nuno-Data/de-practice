-- Monitoring, Security and Certification

-- SQL: find actionable pipeline failures
CREATE TABLE runs AS SELECT * FROM (VALUES ('orders', true, 20, 30), ('customers', true, 90, 60), ('sales', false, 10, 30)) AS t(name, correct, delay, limit_minutes);
SELECT name FROM runs WHERE NOT correct OR delay > limit_minutes ORDER BY name;
-- Result: customers and sales
