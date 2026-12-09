-- Data Marts

-- Why facts are not joined directly
CREATE OR REPLACE TABLE s AS SELECT * FROM (VALUES (1, 10), (1, 10), (1, 10)) AS t(product, amount);
CREATE OR REPLACE TABLE r AS SELECT * FROM (VALUES (1, 4), (1, 4)) AS t(product, amount);
SELECT SUM(s.amount) AS sales, SUM(r.amount) AS returns FROM s JOIN r USING (product);
SELECT a.sales, b.returns
FROM (SELECT product, SUM(amount) AS sales FROM s GROUP BY product) AS a
JOIN (SELECT product, SUM(amount) AS returns FROM r GROUP BY product) AS b USING (product);
-- Result: 60 and 24 are wrong. 30 and 8 are correct.
