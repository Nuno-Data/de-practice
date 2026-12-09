-- Environments: Dev, Test, Prod

-- Deterministic masking keeps joins in a copy
CREATE TABLE prod_customers AS SELECT * FROM (VALUES (1, 'ana@example.com'), (2, 'rui@example.com')) AS t(id, email);
CREATE TABLE dev_customers AS SELECT id, 'user_' || substr(md5(email || 'dev-salt'), 1, 8) || '@example.invalid' AS email FROM prod_customers;
SELECT COUNT(DISTINCT email) = 2 AS still_unique, bool_and(email LIKE '%@example.invalid') AS no_real_email FROM dev_customers;
-- Result: true and true. Same person, same fake value, so joins and uniqueness tests still work.
