-- Capacity and Cost Estimation

-- SQL: rough monthly cost
CREATE TABLE costs AS SELECT * FROM (VALUES ('storage TB-month', 30, 20.0), ('query TB scanned', 200, 6.0), ('stream processing vCPU-hours', 2880, 0.06)) AS t(item, qty, unit_price_usd);
SELECT item, qty * unit_price_usd AS usd FROM costs ORDER BY usd DESC;
-- Result: query 1200, storage 600, streaming 172.8. Illustrative prices: scanning dominates, so partitioning and clustering matter most.
