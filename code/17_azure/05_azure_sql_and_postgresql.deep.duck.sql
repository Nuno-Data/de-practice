-- Azure SQL and PostgreSQL

-- Snapshot and then changes, in the correct order
CREATE TABLE source (id INTEGER, total INTEGER, version INTEGER);
INSERT INTO source VALUES (1, 10, 1), (2, 20, 2);
CREATE TABLE state AS SELECT MAX(version) AS v FROM source;
CREATE TABLE target AS SELECT id, total FROM source;
UPDATE source SET total = 25, version = 3 WHERE id = 2;
INSERT INTO source VALUES (3, 30, 4);
MERGE INTO target USING (SELECT * FROM source WHERE version > (SELECT v FROM state)) AS c ON target.id = c.id WHEN MATCHED THEN UPDATE SET total = c.total WHEN NOT MATCHED THEN INSERT (id, total) VALUES (c.id, c.total);
SELECT * FROM target ORDER BY id;
-- Result: (1, 10), (2, 25), (3, 30)
