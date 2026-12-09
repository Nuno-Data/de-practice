-- Scalability and Reliability

-- Replay rebuilds a wrong output
CREATE TABLE raw AS SELECT * FROM (VALUES (DATE '2026-12-01', 100.0), (DATE '2026-12-01', 50.0), (DATE '2026-12-02', 80.0)) AS t(day, gross);
CREATE TABLE daily AS SELECT day, SUM(gross) * 1.23 AS net FROM raw GROUP BY day;
CREATE OR REPLACE TABLE daily AS SELECT day, round(SUM(gross) / 1.23, 2) AS net FROM raw GROUP BY day;
SELECT * FROM daily ORDER BY day;
-- Result: 121.95 and 65.04. The first logic multiplied by tax instead of dividing; because raw data was kept, the output is simply rebuilt.
