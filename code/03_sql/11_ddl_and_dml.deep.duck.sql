-- DDL and DML

-- Atomic replacement of one day
CREATE TABLE daily (day DATE, total INTEGER);
INSERT INTO daily VALUES (DATE '2026-01-01', 10), (DATE '2026-01-02', 99);
BEGIN;
DELETE FROM daily WHERE day = DATE '2026-01-02';
INSERT INTO daily VALUES (DATE '2026-01-02', 20);
COMMIT;
BEGIN;
DELETE FROM daily;
ROLLBACK;
SELECT COUNT(*) AS days, SUM(total) AS total FROM daily;
-- Result: 2 days and 30. The replacement was kept and the accidental delete was undone.
