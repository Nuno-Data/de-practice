-- Declarative Pipelines

-- Type 2 from out-of-order events
CREATE OR REPLACE TABLE ev AS SELECT * FROM (VALUES (1, 'Lisbon', 3), (1, 'Porto', 1), (1, 'Faro', 2)) AS t(id, city, seq);
SELECT id, city, seq AS start_at, LEAD(seq) OVER (PARTITION BY id ORDER BY seq) AS end_at FROM ev ORDER BY seq;
-- Result: Porto 1 to 2, Faro 2 to 3, Lisbon from 3 with no end. Order comes from the sequence and not from arrival.
