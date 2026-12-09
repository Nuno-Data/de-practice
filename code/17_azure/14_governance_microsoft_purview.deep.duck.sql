-- Governance: Microsoft Purview

-- Migration check
CREATE TABLE old_terms AS SELECT * FROM (VALUES ('revenue', 'ana'), ('churn', 'rui'), ('margin', NULL)) AS t(term, owner);
CREATE TABLE new_terms AS SELECT * FROM (VALUES ('revenue', 'ana'), ('margin', NULL)) AS t(term, owner);
SELECT o.term, n.term IS NULL AS missing, o.owner IS NULL AS no_owner FROM old_terms o LEFT JOIN new_terms n USING (term) WHERE n.term IS NULL OR o.owner IS NULL ORDER BY o.term;
-- Result: churn is missing in the new catalog, margin has no owner
