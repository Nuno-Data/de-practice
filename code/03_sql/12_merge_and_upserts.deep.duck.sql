-- MERGE and Upserts

-- A merge that resists duplicates, stale data and reruns
CREATE TABLE target (id INTEGER PRIMARY KEY, city VARCHAR, version INTEGER);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 3), (1, 'Faro', 2), (2, 'Braga', 1)) AS t(id, city, version);
INSERT INTO target VALUES (1, 'Coimbra', 2);

INSERT INTO target
SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version WHERE excluded.version > target.version;

INSERT INTO target
SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1
ON CONFLICT (id) DO UPDATE SET city = excluded.city, version = excluded.version WHERE excluded.version > target.version;

SELECT * FROM target ORDER BY id;
-- Result: 1 Lisbon version 3 and 2 Braga version 1, even after running it twice
