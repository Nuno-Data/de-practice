-- Governance: Knowledge Catalog (formerly Dataplex)

-- SQL: quality checks
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 50), (2, NULL), (2, 20)) AS t(id, total);
SELECT COUNT(*) - COUNT(DISTINCT id) AS duplicate_ids, SUM(CASE WHEN total IS NULL THEN 1 ELSE 0 END) AS missing_totals FROM orders;
-- Result: 1 duplicate ID and 1 missing total
