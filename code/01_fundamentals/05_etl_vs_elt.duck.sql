-- ETL vs ELT

-- Full rebuild and incremental must agree
CREATE TABLE src(id INT, day INT, total INT);
INSERT INTO src VALUES (1, 1, 10), (2, 1, 20);
CREATE TABLE mart(id INT PRIMARY KEY, day INT, total INT);
INSERT INTO mart SELECT * FROM src;
UPDATE src SET total = 25 WHERE id = 2;
INSERT INTO src VALUES (3, 2, 30);
INSERT INTO mart SELECT * FROM src WHERE day >= 2;
SELECT (SELECT SUM(total) FROM src) AS full_total, (SELECT SUM(total) FROM mart) AS incremental_total;
-- Result: 65 and 60. The filter missed the late change to order 2.

-- The same load with a window and an upsert
CREATE OR REPLACE TABLE src(id INT, day INT, total INT);
INSERT INTO src VALUES (1, 1, 10), (2, 1, 25), (3, 2, 30);
CREATE OR REPLACE TABLE mart(id INT PRIMARY KEY, day INT, total INT);
INSERT INTO mart VALUES (1, 1, 10), (2, 1, 20);
INSERT OR REPLACE INTO mart SELECT * FROM src WHERE day >= 1;
SELECT SUM(total) AS incremental_total FROM mart;
-- Result: 65, equal to the full rebuild
