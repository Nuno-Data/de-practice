-- Design: Multi-Tenant Data Platform

-- Automated isolation test
CREATE TABLE sales AS SELECT * FROM (VALUES ('acme', 100), ('acme', 50), ('globex', 70)) AS t(tenant_id, amount);
CREATE MACRO tenant_sales(t) AS TABLE SELECT * FROM sales WHERE tenant_id = t;
SELECT COUNT(*) FILTER (WHERE tenant_id <> 'acme') AS leaked_rows, SUM(amount) AS acme_total FROM tenant_sales('acme');
-- Result: 0 leaked rows and a total of 150. A test like this runs in CI for every access path, for every tenant pair in a sample.
