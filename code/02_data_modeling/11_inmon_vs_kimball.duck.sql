-- Inmon vs Kimball

-- Measure whether integration is needed
CREATE TABLE crm AS SELECT * FROM (VALUES ('ana@x.com'), ('rui@x.com'), ('eva@x.com')) AS t(email);
CREATE TABLE shop AS SELECT * FROM (VALUES ('ANA@x.com'), ('rui@x.com'), ('ivo@x.com')) AS t(email);

SELECT COUNT(*) FILTER (WHERE s.email IS NOT NULL) AS in_both, COUNT(*) FILTER (WHERE s.email IS NULL) AS only_crm
FROM crm AS c LEFT JOIN shop AS s ON LOWER(s.email) = LOWER(c.email);
-- Result: 2 in both and 1 only in the CRM. High overlap with small differences, here letter case, is a sign that an integration layer will pay off.
