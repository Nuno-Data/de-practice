-- Rollbacks and Deployment Strategies

-- SQL: blue-green tables with a view switch
CREATE TABLE sales_blue AS SELECT 'PT' AS country, 100 AS revenue;
CREATE TABLE sales_green AS SELECT 'PT' AS country, 105 AS revenue;
CREATE VIEW sales AS SELECT * FROM sales_green;
CREATE OR REPLACE VIEW sales AS SELECT * FROM sales_blue;
SELECT revenue FROM sales;
-- Result: 100. Switching the view back to blue is an instant rollback for readers.
