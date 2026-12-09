-- Scalability and Reliability

-- SQL: idempotent load by partition
CREATE TABLE fact AS SELECT * FROM (VALUES (DATE '2026-12-01', 1, 10), (DATE '2026-12-02', 2, 20)) AS t(day, id, amount);
DELETE FROM fact WHERE day = DATE '2026-12-02';
INSERT INTO fact VALUES (DATE '2026-12-02', 2, 20);
DELETE FROM fact WHERE day = DATE '2026-12-02';
INSERT INTO fact VALUES (DATE '2026-12-02', 2, 20);
SELECT COUNT(*) FROM fact;
-- Result: 2. Running the same day twice replaces it instead of duplicating it.
