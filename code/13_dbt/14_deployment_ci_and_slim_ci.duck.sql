-- Deployment, CI and Slim CI

-- A data diff for the reviewer
CREATE OR REPLACE TABLE prod_f AS SELECT * FROM (VALUES (1, 100), (2, 50), (3, 70)) AS t(id, amount);
CREATE OR REPLACE TABLE pr_f AS SELECT * FROM (VALUES (1, 100), (2, 55), (4, 20)) AS t(id, amount);
SELECT COUNT(*) FILTER (WHERE p.id IS NULL) AS added, COUNT(*) FILTER (WHERE n.id IS NULL) AS removed,
    COUNT(*) FILTER (WHERE p.amount <> n.amount) AS changed, SUM(n.amount) - SUM(p.amount) AS total_change
FROM prod_f AS p FULL JOIN pr_f AS n USING (id);
-- Result: 1 added, 1 removed, 1 changed, and the total is 45 lower.
