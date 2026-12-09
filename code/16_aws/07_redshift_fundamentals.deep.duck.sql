-- Redshift Fundamentals

-- A false key gives a wrong answer
CREATE OR REPLACE TABLE d AS SELECT * FROM (VALUES (1, 'A'), (1, 'A')) AS t(id, name);
CREATE OR REPLACE TABLE f AS SELECT * FROM (VALUES (1, 10)) AS t(id, amount);
SELECT SUM(amount) AS with_join FROM f JOIN d USING (id);
SELECT COUNT(*) - COUNT(DISTINCT id) AS duplicate_keys FROM d;
-- Result: 20 although sales are 10, and 1 duplicate key that nobody prevented
