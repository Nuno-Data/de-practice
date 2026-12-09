-- Delta Lake on Databricks

-- The forgotten condition: a delete for an unknown key
CREATE OR REPLACE TABLE t1 (id INTEGER, city VARCHAR, seq INTEGER);
INSERT INTO t1 VALUES (1, 'Porto', 1);
CREATE OR REPLACE TABLE t2 AS SELECT * FROM t1;
CREATE OR REPLACE TABLE ch AS SELECT * FROM (VALUES (1, 'Faro', 2, 'U'), (9, NULL, 2, 'D')) AS t(id, city, seq, op);
MERGE INTO t1 USING ch ON t1.id = ch.id WHEN MATCHED AND ch.op = 'D' THEN DELETE
WHEN MATCHED THEN UPDATE SET city = ch.city, seq = ch.seq
WHEN NOT MATCHED THEN INSERT VALUES (ch.id, ch.city, ch.seq);
MERGE INTO t2 USING ch ON t2.id = ch.id WHEN MATCHED AND ch.op = 'D' AND ch.seq > t2.seq THEN DELETE
WHEN MATCHED AND ch.seq > t2.seq THEN UPDATE SET city = ch.city, seq = ch.seq
WHEN NOT MATCHED AND ch.op <> 'D' THEN INSERT VALUES (ch.id, ch.city, ch.seq);
SELECT (SELECT COUNT(*) FROM t1) AS wrong, (SELECT COUNT(*) FROM t2) AS correct;
-- Result: 2 and 1. The first version inserted a row for the deleted key 9.
