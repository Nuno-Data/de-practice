-- Windowing: Tumbling, Sliding, Session

-- The same events, three answers
CREATE TABLE e AS SELECT * FROM (VALUES (1), (4), (5), (6), (30), (31)) AS t(m);
SELECT 'tumbling 5' AS kind, MAX(n) AS busiest FROM (SELECT m // 5, COUNT(*) AS n FROM e GROUP BY ALL)
UNION ALL
SELECT 'hopping 5 every 1', MAX(n) FROM (SELECT s, COUNT(*) AS n FROM e, range(0, 40) AS r(s) WHERE m >= s AND m < s + 5 GROUP BY s)
UNION ALL
SELECT 'session gap 10', MAX(n) FROM (SELECT g, COUNT(*) AS n FROM (SELECT m, SUM(new) OVER (ORDER BY m) AS g FROM (SELECT m, CASE WHEN m - LAG(m) OVER (ORDER BY m) > 10 THEN 1 ELSE 0 END AS new FROM e)) GROUP BY g)
ORDER BY kind;
-- Result: hopping 3, session 4, tumbling 2
