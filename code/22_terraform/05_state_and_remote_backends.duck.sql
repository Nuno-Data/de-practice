-- State and Remote Backends

-- Plan time grows with state size
CREATE TABLE states AS SELECT * FROM (VALUES ('monolith', 2400), ('network', 150), ('iam', 300), ('data-core', 400), ('team-sales', 120)) AS t(state, resources);
SELECT state, resources, round(resources * 0.25 / 60, 1) AS refresh_minutes FROM states ORDER BY resources DESC LIMIT 2;
-- Result: monolith 2400 resources and 10.0 minutes, data-core 400 and 1.7 minutes. An illustrative 0.25 seconds per resource refresh: splitting makes everyday plans fast.
