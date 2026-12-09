-- Reconciliation and Source-to-Target Checks

-- SQL: counts and sums by day
CREATE TABLE src AS SELECT * FROM (VALUES ('2026-12-01', 1, 10.0), ('2026-12-01', 2, 20.0), ('2026-12-02', 3, 5.0)) AS t(day, id, amount);
CREATE TABLE tgt AS SELECT * FROM (VALUES ('2026-12-01', 1, 10.0), ('2026-12-01', 2, 20.0), ('2026-12-02', 3, 50.0)) AS t(day, id, amount);
SELECT s.day, s.n, t.n AS tn, s.total, t.total AS ttotal FROM (SELECT day, COUNT(*) n, SUM(amount) total FROM src GROUP BY day) s JOIN (SELECT day, COUNT(*) n, SUM(amount) total FROM tgt GROUP BY day) t USING (day) WHERE s.n <> t.n OR s.total <> t.total;
-- Result: 2026-12-02, counts 1 and 1, totals 5 and 50. Counts alone would pass.

-- SQL: keys missing on either side
CREATE TABLE a AS SELECT * FROM (VALUES (1), (2), (3)) t(id);
CREATE TABLE b AS SELECT * FROM (VALUES (2), (3), (4)) t(id);
SELECT COALESCE(a.id, b.id) AS id, CASE WHEN b.id IS NULL THEN 'missing in target' ELSE 'extra in target' END AS issue FROM a FULL JOIN b ON a.id = b.id WHERE a.id IS NULL OR b.id IS NULL ORDER BY id;
-- Result: 1 missing in target, 4 extra in target
