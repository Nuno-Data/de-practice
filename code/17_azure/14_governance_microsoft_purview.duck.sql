-- Governance: Microsoft Purview

-- SQL: catalog completeness
CREATE TABLE assets AS SELECT * FROM (VALUES ('orders', 'sales', 'Orders by customer'), ('customers', NULL, 'Customers'), ('tmp_1', NULL, NULL)) AS t(name, owner, description);
SELECT COUNT(*) AS assets, COUNT(owner) AS with_owner, COUNT(description) AS with_description FROM assets;
-- Result: 3 assets, 1 with owner, 2 with description
