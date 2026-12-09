-- Grain and Fact Tables

-- Allocate without losing a cent
CREATE TABLE lines AS SELECT * FROM (VALUES (1, 1), (1, 2), (1, 3)) AS t(order_id, line);
CREATE TABLE fees AS SELECT 1 AS order_id, 1000 AS fee_cents;

WITH a AS (
    SELECT l.order_id, l.line, f.fee_cents, f.fee_cents // COUNT(*) OVER (PARTITION BY l.order_id) AS base,
           f.fee_cents % COUNT(*) OVER (PARTITION BY l.order_id) AS remainder,
           ROW_NUMBER() OVER (PARTITION BY l.order_id ORDER BY l.line) AS rn
    FROM lines AS l JOIN fees AS f USING (order_id)
)
SELECT line, base + CASE WHEN rn <= remainder THEN 1 ELSE 0 END AS cents FROM a ORDER BY line;
-- Result: 334, 333 and 333 cents, which add up to exactly 1000.
