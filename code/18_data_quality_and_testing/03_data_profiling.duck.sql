-- Data Profiling

-- SQL: profile with SUMMARIZE
CREATE TABLE src AS SELECT range AS id, CASE WHEN range % 10 = 0 THEN NULL ELSE range % 7 END AS score, CASE WHEN range % 3 = 0 THEN 'N/A' ELSE 'ok' END AS status FROM range(100);
SELECT column_name, approx_unique, null_percentage FROM (SUMMARIZE src) ORDER BY column_name;
-- Result: id about 100 distinct, score 7 distinct with 10 percent null, status 2 distinct with 0 percent null. Distinct counts are approximate.

-- SQL: hidden placeholders
SELECT status, COUNT(*) AS n FROM src GROUP BY status ORDER BY n DESC;
-- Result: ok 66, N/A 34. 'N/A' is a missing value that a null check cannot see.
