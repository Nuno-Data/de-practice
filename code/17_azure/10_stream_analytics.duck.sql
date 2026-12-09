-- Stream Analytics

-- SQL: tumbling window in DuckDB
CREATE TABLE readings AS SELECT * FROM (VALUES (TIMESTAMP '2026-12-01 10:00:20', 'a', 20), (TIMESTAMP '2026-12-01 10:03:00', 'a', 30), (TIMESTAMP '2026-12-01 10:06:00', 'a', 50)) AS t(ts, device, temp);
SELECT strftime(time_bucket(INTERVAL '5 minutes', ts), '%H:%M') AS window_start, device, AVG(temp) AS avg_temp FROM readings GROUP BY 1, 2 ORDER BY 1;
-- Result: 10:00 a 25.0, 10:05 a 50.0

-- SQL: join with reference data
CREATE TABLE devices AS SELECT * FROM (VALUES ('a', 28), ('b', 60)) AS t(device, max_temp);
SELECT r.device, r.temp FROM readings r JOIN devices d USING (device) WHERE r.temp > d.max_temp ORDER BY r.temp;
-- Result: a 30 and a 50
