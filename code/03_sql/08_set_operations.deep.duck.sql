-- Set Operations

-- EXCEPT misses duplicate counts
CREATE TABLE a AS SELECT * FROM (VALUES (1), (1), (2)) AS t(id);
CREATE TABLE b AS SELECT * FROM (VALUES (1), (2)) AS t(id);

SELECT COUNT(*) AS except_difference FROM (SELECT id FROM a EXCEPT SELECT id FROM b) AS x;

SELECT COUNT(*) AS except_all_difference FROM (SELECT id FROM a EXCEPT ALL SELECT id FROM b) AS x;
-- Result: 0, then 1. EXCEPT ALL notices the extra copy.
