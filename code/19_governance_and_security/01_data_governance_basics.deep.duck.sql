-- Data Governance Basics

-- Coverage of tier 1 assets
CREATE TABLE assets AS SELECT * FROM (VALUES ('fct_sales', 1, 'ana', TRUE, 'internal'), ('dim_customer', 1, 'rui', FALSE, 'confidential'), ('fct_stock', 1, NULL, TRUE, NULL), ('tmp_a', 3, NULL, FALSE, NULL)) AS t(name, tier, owner, has_tests, classification);
SELECT name, (owner IS NULL)::INT + (NOT has_tests)::INT + (classification IS NULL)::INT AS gaps FROM assets WHERE tier = 1 ORDER BY gaps DESC, name;
-- Result: fct_stock 2 gaps, dim_customer 1, fct_sales 0. Work starts on the important assets with most gaps.
