-- Data Classification

-- SQL: table level is the highest column level
CREATE TABLE col_labels AS SELECT * FROM (VALUES ('customers', 'name', 2), ('customers', 'card', 3), ('stores', 'city', 1)) AS t(tbl, col, level);
SELECT tbl, MAX(level) AS level FROM col_labels GROUP BY tbl ORDER BY tbl;
-- Result: customers 3, stores 1
