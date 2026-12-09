-- Row and Column-Level Security

-- SQL: row filter through a mapping table
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 100), ('Lisboa', 200), ('Faro', 50)) AS t(store, amount);
CREATE TABLE user_stores AS SELECT * FROM (VALUES ('ana', 'Porto'), ('ana', 'Faro'), ('rui', 'Lisboa')) AS t(usr, store);
SELECT s.* FROM sales s JOIN user_stores u USING (store) WHERE u.usr = 'ana' ORDER BY store;
-- Result: Faro 50, Porto 100

-- SQL: column masking by role
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'ana@example.com')) AS t(id, email);
SELECT id, CASE WHEN 'analyst' = 'privacy_officer' THEN email ELSE regexp_replace(email, '^(.).*@', '\1***@') END AS email FROM customers;
-- Result: 1, a*@example.com for the analyst role
