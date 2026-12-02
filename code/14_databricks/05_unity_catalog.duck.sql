-- Unity Catalog

-- SQL: a limited view in DuckDB
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'Ana', 'ana@example.com', 'north'), (2, 'Rui', 'rui@example.com', 'south')) AS t(id, name, email, region);
CREATE VIEW north_customers AS SELECT id, name FROM customers WHERE region = 'north';
SELECT * FROM north_customers;
-- Result: (1, Ana). The practice view does not enforce user permissions.
