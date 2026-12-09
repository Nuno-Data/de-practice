-- Design: CDC Replication Platform

-- SQL: apply the latest change per key
CREATE TABLE target (id INTEGER PRIMARY KEY, email VARCHAR);
INSERT INTO target VALUES (1, 'ana@old.example'), (2, 'rui@example.com');
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'u', 'ana@new.example', 101), (1, 'u', 'ana@newer.example', 105), (2, 'd', NULL, 103), (3, 'c', 'eva@example.com', 104)) AS t(id, op, email, lsn);
CREATE TABLE latest AS SELECT * FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY lsn DESC) = 1;
DELETE FROM target WHERE id IN (SELECT id FROM latest WHERE op = 'd');
INSERT OR REPLACE INTO target SELECT id, email FROM latest WHERE op <> 'd';
SELECT * FROM target ORDER BY id;
-- Result: (1, ana@newer.example) and (3, eva@example.com). Only the newest change per key is applied, and the deleted row is gone.
