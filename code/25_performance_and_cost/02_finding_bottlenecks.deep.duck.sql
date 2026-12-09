-- Finding Bottlenecks

-- Find the hot key behind a straggler
CREATE TABLE ev AS SELECT CASE WHEN i % 10 < 6 THEN NULL ELSE i % 5000 END AS customer_id FROM range(100000) t(i);
SELECT customer_id, count(*) AS n FROM ev GROUP BY customer_id ORDER BY n DESC LIMIT 2;
-- Result: (None, 60000) first, then customers with only 20 rows each. Sixty percent of rows have a NULL key, so they all land in one task: filter them or handle them separately.
