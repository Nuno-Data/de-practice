-- Azure SQL and PostgreSQL

-- SQL: incremental extract with a safe high watermark
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 100), (2, 105), (3, 111), (4, 118)) AS t(id, version);
SELECT id FROM orders WHERE version > 100 AND version <= 111 ORDER BY id;
-- Result: 2 and 3. Row 4 waits for the next run, because the upper limit was fixed first.

-- SQL: apply change rows
CREATE TABLE target (id INTEGER, total INTEGER);
INSERT INTO target VALUES (1, 10), (2, 20);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 15, 'U'), (2, NULL, 'D'), (3, 30, 'I')) AS t(id, total, op);
MERGE INTO target USING changes ON target.id = changes.id WHEN MATCHED AND op = 'D' THEN DELETE WHEN MATCHED THEN UPDATE SET total = changes.total WHEN NOT MATCHED AND op <> 'D' THEN INSERT (id, total) VALUES (changes.id, changes.total);
SELECT * FROM target ORDER BY id;
-- Result: (1, 15) and (3, 30)
