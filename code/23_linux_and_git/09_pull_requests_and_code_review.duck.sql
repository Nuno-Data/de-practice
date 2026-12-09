-- Pull Requests and Code Review

-- SQL: review time by pull request size
CREATE TABLE prs AS SELECT * FROM (VALUES (1, 80, 3), (2, 150, 5), (3, 600, 30), (4, 1200, 72), (5, 50, 2)) AS t(id, lines, hours_to_merge);
SELECT CASE WHEN lines <= 400 THEN 'small' ELSE 'large' END AS size, round(AVG(hours_to_merge), 1) AS avg_hours FROM prs GROUP BY size ORDER BY size;
-- Result: large 51.0, small 3.3. Illustrative numbers in a common pattern: large pull requests wait much longer.
