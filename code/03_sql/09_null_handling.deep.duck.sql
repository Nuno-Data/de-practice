-- NULL Handling

-- Two conditions that do not cover the table
CREATE TABLE t AS SELECT * FROM (VALUES (1, 5), (2, 7), (3, NULL)) AS v(id, x);

SELECT (SELECT COUNT(*) FROM t WHERE x = 5) AS equal_five,
       (SELECT COUNT(*) FROM t WHERE NOT (x = 5)) AS not_five,
       (SELECT COUNT(*) FROM t) AS all_rows,
       (SELECT COUNT(*) FROM t WHERE x IS DISTINCT FROM 5) AS distinct_from_five;
-- Result: 1, 1, 3 and 2. Only IS DISTINCT FROM includes the null row.
