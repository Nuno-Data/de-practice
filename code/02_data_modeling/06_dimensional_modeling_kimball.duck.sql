-- Dimensional Modeling (Kimball)

-- Allocate a shared sale with a weighted bridge
CREATE TABLE sales AS SELECT 1 AS sale_id, 100 AS amount;
CREATE TABLE bridge AS SELECT * FROM (VALUES (1, 'Ana', 0.6), (1, 'Rui', 0.4)) AS t(sale_id, person, weight);

SELECT SUM(s.amount) AS unweighted, SUM(s.amount * b.weight) AS weighted FROM sales AS s JOIN bridge AS b USING (sale_id);

SELECT b.person, s.amount * b.weight AS credited FROM sales AS s JOIN bridge AS b USING (sale_id) ORDER BY b.person;
-- Result: 200 without weights, 100 with them. Ana is credited 60 and Rui 40.
