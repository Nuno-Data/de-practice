-- Storage Layout Optimization

-- SQL: partition pruning in a Hive layout
COPY (SELECT i AS id, DATE '2026-12-01' + CAST(i % 5 AS INTEGER) AS day, i % 100 AS v FROM range(50000) t(i)) TO 'events' (FORMAT parquet, PARTITION_BY (day));
SELECT count(*) FROM read_parquet('events/*/*.parquet', hive_partitioning = true) WHERE day = '2026-12-03';
-- Result: 10000. Only the day=2026-12-03 folder needs to be read.

-- SQL: column statistics let the engine skip row groups
COPY (SELECT i AS id, i % 7 AS k FROM range(1000000) t(i) ORDER BY id) TO 'sorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 100000);
SELECT count(*) AS groups, min(stats_min_value), max(stats_max_value) FROM parquet_metadata('sorted.parquet') WHERE path_in_schema = 'id';
-- Result: (10, '0', '999999'). Ten row groups, each with its own min and max for id, so a filter like id < 50000 only needs the first group.
