-- What a Data Warehouse Is

-- SQL: combine two sources
CREATE TABLE crm_customers AS SELECT * FROM (VALUES (1, 'ANA@EXAMPLE.COM'), (2, 'rui@example.com')) AS t(id, email);
CREATE TABLE web_orders AS SELECT * FROM (VALUES (10, 'ana@example.com', 50), (11, 'rui@example.com', 20)) AS t(order_id, email, total);
SELECT c.id, SUM(o.total) AS revenue
FROM crm_customers AS c JOIN web_orders AS o ON LOWER(c.email) = LOWER(o.email)
GROUP BY c.id ORDER BY c.id;
-- Result: customer 1 has 50, and customer 2 has 20.

-- SQL: keep history
CREATE TABLE prices AS SELECT * FROM (VALUES
    (1, 10, DATE '2025-01-01', DATE '2026-01-01'),
    (1, 12, DATE '2026-01-01', NULL)
) AS t(product_id, price, valid_from, valid_to);
SELECT price FROM prices
WHERE product_id = 1 AND DATE '2025-06-01' >= valid_from
  AND (valid_to IS NULL OR DATE '2025-06-01' < valid_to);
-- Result: 10

-- SQL: answer a business question
CREATE TABLE sales AS SELECT * FROM (VALUES
    (DATE '2025-01-10', 100), (DATE '2026-01-10', 130)
) AS t(day, amount);
SELECT YEAR(day) AS year, SUM(amount) AS revenue,
    SUM(amount) - LAG(SUM(amount)) OVER (ORDER BY YEAR(day)) AS change
FROM sales GROUP BY year ORDER BY year;
-- Result: 2026 is 30 higher than 2025.
