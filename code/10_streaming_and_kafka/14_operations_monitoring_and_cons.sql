-- Operations, Monitoring and Consumer Lag

-- SQL: find stuck partitions
CREATE TABLE lag_samples (partition_id INTEGER, sampled_at INTEGER, committed INTEGER, latest INTEGER);
INSERT INTO lag_samples VALUES (0, 1, 100, 110), (0, 2, 100, 130), (1, 1, 50, 60), (1, 2, 65, 70);
SELECT partition_id FROM (
    SELECT *, LAG(committed) OVER (PARTITION BY partition_id ORDER BY sampled_at) AS previous
    FROM lag_samples
) AS x WHERE sampled_at = 2 AND committed = previous AND latest > committed;
-- Result: 0
