-- Workload Management and Concurrency

-- SQL: summarize a query history
CREATE TABLE queries AS SELECT * FROM (VALUES
    ('bi', 1, 4, 2), ('bi', 20, 5, 1), ('etl', 2, 100, 50)
) AS t(workload, queue_seconds, run_seconds, cost);
SELECT workload, MAX(queue_seconds) AS max_queue, SUM(cost) AS cost FROM queries GROUP BY workload ORDER BY workload;
-- Result: bi has a maximum queue of 20 and cost of 3. etl has 2 and 50.

-- SQL: find the 95th percentile
SELECT workload, QUANTILE_CONT(queue_seconds, 0.95) AS p95_queue
FROM queries GROUP BY workload ORDER BY workload;
-- Result: bi is 19.05, and etl is 2.0.
