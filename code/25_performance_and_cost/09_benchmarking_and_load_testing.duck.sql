-- Benchmarking and Load Testing

-- SQL: compare two layouts on the same data
CREATE TABLE ev AS SELECT i AS id, i % 50 AS tenant, random() AS v FROM range(300000) t(i);
COPY (SELECT * FROM ev ORDER BY tenant) TO 'sorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 10000);
COPY (SELECT * FROM ev ORDER BY id) TO 'unsorted.parquet' (FORMAT parquet, ROW_GROUP_SIZE 10000);
SELECT (SELECT count(DISTINCT row_group_id) FROM parquet_metadata('sorted.parquet') WHERE path_in_schema = 'tenant' AND CAST(stats_min_value AS INTEGER) <= 7 AND CAST(stats_max_value AS INTEGER) >= 7) AS sorted_groups, (SELECT count(DISTINCT row_group_id) FROM parquet_metadata('unsorted.parquet') WHERE path_in_schema = 'tenant' AND CAST(stats_min_value AS INTEGER) <= 7 AND CAST(stats_max_value AS INTEGER) >= 7) AS unsorted_groups;
-- Result: (1, 30). A filter on tenant 7 has to read 1 row group in the sorted file but all 30 in the unsorted one.
