-- Pull Requests and Code Review

-- A data diff for reviewers
CREATE TABLE prod AS SELECT * FROM (VALUES (1, 100.0), (2, 50.0), (3, 75.0)) AS t(order_id, revenue);
CREATE TABLE pr AS SELECT * FROM (VALUES (1, 100.0), (2, 45.0), (4, 20.0)) AS t(order_id, revenue);
SELECT COALESCE(p.order_id, r.order_id) AS order_id, CASE WHEN r.order_id IS NULL THEN 'removed' WHEN p.order_id IS NULL THEN 'added' ELSE 'changed' END AS change FROM prod p FULL JOIN pr r USING (order_id) WHERE p.revenue IS DISTINCT FROM r.revenue ORDER BY order_id;
-- Result: 2 changed, 3 removed, 4 added. Reviewers see exactly which rows the change affects, not only the SQL.
