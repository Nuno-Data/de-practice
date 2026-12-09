-- Zones and Medallion Architecture

-- Which gold days must be rebuilt?
CREATE OR REPLACE TABLE changes AS SELECT * FROM (VALUES
    (7, DATE '2026-01-02', DATE '2026-01-05'), (8, DATE '2026-01-05', DATE '2026-01-05'), (9, DATE '2026-01-02', DATE '2026-01-05')
) AS t(order_id, order_day, arrived);
SELECT DISTINCT order_day FROM changes WHERE arrived = DATE '2026-01-05' ORDER BY order_day;
-- Result: 2026-01-02 and 2026-01-05
