-- Loading Strategies

-- A merge that ignores old versions and can run twice
CREATE OR REPLACE TABLE tgt (id INTEGER, city VARCHAR, seq INTEGER);
INSERT INTO tgt VALUES (1, 'Porto', 5), (2, 'Faro', 2);
CREATE OR REPLACE TABLE src AS SELECT * FROM (VALUES
    (1, 'Old', 4), (2, 'Braga', 3), (2, 'Lagos', 4), (3, 'Evora', 1)
) AS t(id, city, seq);
CREATE OR REPLACE TABLE latest AS SELECT * FROM src
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY seq DESC) = 1;
MERGE INTO tgt USING latest AS s ON tgt.id = s.id
WHEN MATCHED AND s.seq > tgt.seq THEN UPDATE SET city = s.city, seq = s.seq
WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.city, s.seq);
MERGE INTO tgt USING latest AS s ON tgt.id = s.id
WHEN MATCHED AND s.seq > tgt.seq THEN UPDATE SET city = s.city, seq = s.seq
WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.city, s.seq);
SELECT * FROM tgt ORDER BY id;
-- Result: 1 Porto 5, 2 Lagos 4, 3 Evora 1
