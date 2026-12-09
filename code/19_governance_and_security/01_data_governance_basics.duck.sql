-- Data Governance Basics

-- SQL: governance coverage
CREATE TABLE assets AS SELECT * FROM (VALUES ('sales', 'ana', 'internal'), ('customers', 'rui', 'confidential'), ('tmp_x', NULL, NULL), ('events', 'eva', NULL)) AS t(name, owner, classification);
SELECT ROUND(AVG(CASE WHEN owner IS NOT NULL THEN 100.0 ELSE 0 END), 1) AS owned_pct, ROUND(AVG(CASE WHEN classification IS NOT NULL THEN 100.0 ELSE 0 END), 1) AS classified_pct FROM assets;
-- Result: owned 75.0 percent, classified 50.0 percent
