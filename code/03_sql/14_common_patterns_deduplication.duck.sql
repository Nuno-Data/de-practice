-- Common Patterns: Deduplication, Gaps and Islands, Running Totals

-- Longest streak, with the duplicate day handled
CREATE TABLE logins AS SELECT * FROM (VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-01'), (1, DATE '2026-01-02'), (1, DATE '2026-01-03'), (1, DATE '2026-01-05')) AS t(user_id, day);

WITH days AS (SELECT DISTINCT user_id, day FROM logins),
marked AS (SELECT *, CASE WHEN day - LAG(day) OVER (PARTITION BY user_id ORDER BY day) = 1 THEN 0 ELSE 1 END AS starts FROM days),
grouped AS (SELECT *, SUM(starts) OVER (PARTITION BY user_id ORDER BY day ROWS UNBOUNDED PRECEDING) AS streak FROM marked)
SELECT user_id, MIN(day) AS first_day, COUNT(*) AS days FROM grouped GROUP BY user_id, streak ORDER BY days DESC LIMIT 1;
-- Result: user 1 has a 3-day streak from January 1.
