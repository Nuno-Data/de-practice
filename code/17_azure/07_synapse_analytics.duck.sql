-- Synapse Analytics

-- SQL: staging, then swap
CREATE TABLE sales AS SELECT 1 AS id, 10 AS total;
CREATE TABLE sales_new AS SELECT * FROM (VALUES (1, 12), (2, 20)) AS t(id, total);
ALTER TABLE sales RENAME TO sales_old;
ALTER TABLE sales_new RENAME TO sales;
SELECT COUNT(*), SUM(total) FROM sales;
-- Result: 2 rows, total 32
