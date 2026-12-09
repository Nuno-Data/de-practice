-- Ownership, Stewardship and Roles

-- SQL: assets whose owner left
CREATE TABLE assets AS SELECT * FROM (VALUES ('sales', 'ana'), ('stock', 'old_user'), ('hr', 'rui')) AS t(name, owner);
CREATE TABLE employees AS SELECT * FROM (VALUES ('ana'), ('rui')) AS t(login);
SELECT name FROM assets WHERE owner NOT IN (SELECT login FROM employees);
-- Result: stock
