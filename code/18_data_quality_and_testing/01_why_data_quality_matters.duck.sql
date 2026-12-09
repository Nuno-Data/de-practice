-- Why Data Quality Matters

-- SQL: one bad row changes a key number
CREATE TABLE sales AS SELECT * FROM (VALUES (1, 100.0), (2, 120.0), (3, 12000.0)) AS t(id, amount);
SELECT AVG(amount) AS mean, MEDIAN(amount) AS median FROM sales;
-- Result: mean 4073.33, median 120. One amount entered in cents instead of euros.
