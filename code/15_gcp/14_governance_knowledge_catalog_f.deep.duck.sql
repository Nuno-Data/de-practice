-- Governance: Knowledge Catalog (formerly Dataplex)

-- Masking by role
CREATE OR REPLACE TABLE people AS SELECT * FROM (VALUES (1, 'ana@example.com', 'PT'), (2, 'rui@example.com', 'PT')) AS t(id, email, country);
SELECT id, CASE WHEN role = 'privacy' THEN email ELSE 'xxx@' || split_part(email, '@', 2) END AS email
FROM people CROSS JOIN (VALUES ('analyst')) AS r(role) ORDER BY id;
-- Result: both rows show xxx@example.com for an analyst
