-- Monitoring, Security and Certification

-- SQL: alert when a dataset is stale
CREATE TABLE status AS SELECT * FROM (VALUES ('orders', 30, 60), ('customers', 180, 120)) AS t(dataset, age_minutes, limit_minutes);
SELECT dataset FROM status WHERE age_minutes > limit_minutes;
-- Result: customers
