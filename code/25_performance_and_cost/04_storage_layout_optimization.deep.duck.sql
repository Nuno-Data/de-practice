-- Storage Layout Optimization

-- Sorting improves compression
CREATE TABLE logs AS SELECT i AS id, ['GET', 'POST', 'PUT', 'DELETE'][1 + CAST(hash(i) % 4 AS INTEGER)] AS method, CAST(hash(i * 3) % 500 AS INTEGER) AS status FROM range(500000) t(i);
COPY (SELECT method, status FROM logs) TO 'unsorted.parquet' (FORMAT parquet);
COPY (SELECT method, status FROM logs ORDER BY method, status) TO 'sorted.parquet' (FORMAT parquet);
SELECT (SELECT sum(total_compressed_size) FROM parquet_metadata('sorted.parquet')) < (SELECT sum(total_compressed_size) FROM parquet_metadata('unsorted.parquet')) / 2 AS less_than_half;
-- Result: True. The same two columns sorted take less than half the space, because runs of equal values compress very well.
