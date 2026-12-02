-- The Small Files Problem and Compaction

-- SQL: find partitions to compact
CREATE TABLE files AS SELECT * FROM (VALUES ('d1', 2), ('d1', 3), ('d1', 4), ('d2', 300)) AS t(day, size_mb);
SELECT day, COUNT(*) AS files, AVG(size_mb) AS average_mb FROM files GROUP BY day HAVING COUNT(*) >= 3 AND AVG(size_mb) < 64;
-- Result: d1 has 3 files averaging 3 MB.
