-- Sensors and Event-Driven Triggers

-- SQL: wait for every required dataset
CREATE TABLE required_data (dataset TEXT PRIMARY KEY);
CREATE TABLE ready_data (dataset TEXT PRIMARY KEY);
INSERT INTO required_data VALUES ('orders'), ('customers');
INSERT INTO ready_data VALUES ('orders');
SELECT r.dataset FROM required_data AS r LEFT JOIN ready_data AS d ON d.dataset = r.dataset WHERE d.dataset IS NULL;
-- Result: customers is missing.
