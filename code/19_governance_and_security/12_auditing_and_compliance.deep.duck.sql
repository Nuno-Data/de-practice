-- Auditing and Compliance

-- Evidence of reviewed changes
CREATE TABLE deploys AS SELECT * FROM (VALUES ('d1', 'pr-10'), ('d2', NULL), ('d3', 'pr-12')) AS t(deploy_id, pr);
CREATE TABLE prs AS SELECT * FROM (VALUES ('pr-10', 'ana', 'rui'), ('pr-12', 'eva', 'eva')) AS t(pr, author, reviewer);
SELECT d.deploy_id, CASE WHEN p.pr IS NULL THEN 'no review' WHEN p.author = p.reviewer THEN 'self-approved' ELSE 'ok' END AS status FROM deploys d LEFT JOIN prs p USING (pr) ORDER BY d.deploy_id;
-- Result: d1 ok, d2 no review, d3 self-approved. Two findings an auditor would raise.
