-- Data Architecture Patterns: Lambda, Kappa, Data Mesh

-- Provisional and final, clearly labelled
CREATE TABLE speed(day INT, total INT); CREATE TABLE final(day INT, total INT);
INSERT INTO speed VALUES (1, 98), (2, 51); INSERT INTO final VALUES (1, 100);
SELECT s.day, COALESCE(f.total, s.total) AS total, f.day IS NOT NULL AS is_final
FROM speed s LEFT JOIN final f USING (day) ORDER BY s.day;
-- Result: Day 1 has 100 and is final. Day 2 has 51 and is provisional.
