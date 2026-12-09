-- Access Control: RBAC and ABAC

-- Effective access across group paths
CREATE TABLE user_groups AS SELECT * FROM (VALUES ('ana', 'analysts'), ('ana', 'project_x')) AS t(usr, grp);
CREATE TABLE group_grants AS SELECT * FROM (VALUES ('analysts', 'gold.sales'), ('project_x', 'silver.customers_raw')) AS t(grp, obj);
SELECT DISTINCT g.obj FROM user_groups u JOIN group_grants g USING (grp) WHERE u.usr = 'ana' ORDER BY 1;
-- Result: gold.sales and silver.customers_raw. A forgotten project group gives raw customer data.
