-- Reconciliation and Source-to-Target Checks

-- Opposite errors cancel in a net total
CREATE TABLE src AS SELECT * FROM (VALUES (1, 100.00), (2, -100.00), (3, 50.00)) AS t(id, amount);
CREATE TABLE tgt AS SELECT * FROM (VALUES (1, 100.00), (3, 50.00), (4, -100.00)) AS t(id, amount);
SELECT (SELECT SUM(amount) FROM src) = (SELECT SUM(amount) FROM tgt) AS net_equal, (SELECT COUNT(*) FROM src) = (SELECT COUNT(*) FROM tgt) AS count_equal, (SELECT COUNT(*) FROM src FULL JOIN tgt USING (id) WHERE src.id IS NULL OR tgt.id IS NULL) AS key_differences;
-- Result: net equal true, count equal true, 2 key differences. Only the key comparison finds the problem.
