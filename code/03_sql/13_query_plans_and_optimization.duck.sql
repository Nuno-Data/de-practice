-- Query Plans and Optimization

-- Correlated columns break independence
CREATE TABLE customers AS SELECT range AS id, CASE WHEN range % 10 = 0 THEN 'Porto' ELSE 'Paris' END AS city, CASE WHEN range % 10 = 0 THEN 'PT' ELSE 'FR' END AS country FROM range(1000);

SELECT COUNT(*) FILTER (WHERE city = 'Porto') / 1000.0 AS p_city,
       COUNT(*) FILTER (WHERE country = 'PT') / 1000.0 AS p_country,
       COUNT(*) FILTER (WHERE city = 'Porto') * COUNT(*) FILTER (WHERE country = 'PT') / 1000.0 AS independent_estimate,
       COUNT(*) FILTER (WHERE city = 'Porto' AND country = 'PT') AS actual
FROM customers;
-- Result: each condition keeps 10 percent. Assuming independence predicts 10 rows, while 100 actually match.
