-- Access Control: RBAC and ABAC

-- SQL: RBAC with roles in a warehouse (simulation)
CREATE TABLE grants AS SELECT * FROM (VALUES ('analyst', 'gold.sales', 'SELECT'), ('engineer', 'silver.orders', 'MODIFY'), ('engineer', 'gold.sales', 'SELECT')) AS t(role, obj, priv);
CREATE TABLE members AS SELECT * FROM (VALUES ('ana', 'analyst'), ('rui', 'engineer')) AS t(usr, role);
SELECT m.usr, g.obj, g.priv FROM members m JOIN grants g USING (role) WHERE m.usr = 'ana';
-- Result: ana may SELECT gold.sales
