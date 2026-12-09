-- Data Profiling

-- Candidate keys from a profile
CREATE TABLE t AS SELECT range AS id, range % 50 AS store, range // 2 AS ticket FROM range(1000);
SELECT COUNT(*) AS n, COUNT(DISTINCT id) AS id_d, COUNT(DISTINCT store) AS store_d, COUNT(DISTINCT ticket) AS ticket_d, COUNT(DISTINCT (store, ticket)) AS pair_d FROM t;
-- Result: 1000 rows: id 1000 (key), store 50, ticket 500, store plus ticket 1000 (also a key)
