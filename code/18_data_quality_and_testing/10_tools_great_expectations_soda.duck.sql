-- Tools: Great Expectations, Soda, dbt Tests

-- SQL: what a dbt generic test compiles to (unique)
CREATE TABLE dim_customer AS SELECT * FROM (VALUES (1), (2), (2), (NULL)) AS t(customer_id);
SELECT customer_id, COUNT(*) AS n FROM dim_customer WHERE customer_id IS NOT NULL GROUP BY customer_id HAVING COUNT(*) > 1;
-- Result: customer 2 twice. dbt fails the test when this returns rows.
