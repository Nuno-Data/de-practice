-- Jobs, CronJobs and Resource Limits

-- Right-sizing from measured usage
CREATE TABLE usage AS SELECT 'etl' AS job, mem_mi FROM (VALUES (1100), (1250), (1180), (1900), (1300), (1220), (1270), (1150), (1310), (1240)) AS t(mem_mi);
SELECT job, quantile_cont(mem_mi, 0.95) AS p95, CAST(ceil(MAX(mem_mi) * 1.25 / 256) * 256 AS INTEGER) AS limit_mi FROM usage GROUP BY job;
-- Result: p95 about 1634 MiB and a limit of 2560 MiB: peak plus 25 percent headroom, rounded up to 256 MiB steps.
