-- Set Operations

-- UNION and UNION ALL
CREATE TABLE web (email TEXT);
CREATE TABLE store (email TEXT);
INSERT INTO web VALUES ('ana@example.com'), ('rui@example.com');
INSERT INTO store VALUES ('ana@example.com'), ('eva@example.com');

SELECT COUNT(*) FROM (SELECT email FROM web UNION SELECT email FROM store) AS x;
SELECT COUNT(*) FROM (SELECT email FROM web UNION ALL SELECT email FROM store) AS x;
-- Result: 3, then 4

-- INTERSECT and EXCEPT
SELECT email FROM web INTERSECT SELECT email FROM store;
SELECT email FROM web EXCEPT SELECT email FROM store;
-- Result: Ana is in both. Rui is only on the web.

-- Label sources
SELECT email, 'web' AS source FROM web
UNION ALL
SELECT email, 'store' FROM store
ORDER BY email, source;
-- Result: four rows with their source

-- Compare two tables in both directions
SELECT 'web only' AS difference, email FROM (SELECT email FROM web EXCEPT SELECT email FROM store) AS a
UNION ALL
SELECT 'store only', email FROM (SELECT email FROM store EXCEPT SELECT email FROM web) AS b
ORDER BY email;
-- Result: Eva is store only, and Rui is web only.

-- Compare duplicate counts too
CREATE TABLE source_rows (id INTEGER);
CREATE TABLE target_rows (id INTEGER);
INSERT INTO source_rows VALUES (1), (1), (2);
INSERT INTO target_rows VALUES (1), (2);
SELECT id, SUM(source_count) AS source_count, SUM(target_count) AS target_count
FROM (
    SELECT id, 1 AS source_count, 0 AS target_count FROM source_rows
    UNION ALL
    SELECT id, 0, 1 FROM target_rows
) AS x
GROUP BY id HAVING SUM(source_count) <> SUM(target_count);
-- Result: ID 1 appears twice in source and once in target.
