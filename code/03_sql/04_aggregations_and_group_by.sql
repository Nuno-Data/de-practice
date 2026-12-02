-- Aggregations and GROUP BY

-- Compare counts
CREATE TABLE sales (sale_id INTEGER, city TEXT, customer_id INTEGER, amount REAL);
INSERT INTO sales VALUES
    (1, 'Porto', 1, 50), (2, 'Porto', 1, 30), (3, 'Lisbon', 2, 20), (4, 'Lisbon', NULL, 10);
SELECT COUNT(*), COUNT(customer_id), COUNT(DISTINCT customer_id) FROM sales;
-- Result: 4, 3, 2

-- Group and filter
SELECT city, COUNT(*) AS sales, SUM(amount) AS revenue, AVG(amount) AS average
FROM sales GROUP BY city HAVING SUM(amount) >= 50;
-- Result: Porto, 2 sales, 80 revenue, 40 average

-- Conditional aggregation
SELECT city,
    SUM(CASE WHEN amount >= 25 THEN 1 ELSE 0 END) AS large_sales,
    SUM(CASE WHEN amount < 25 THEN 1 ELSE 0 END) AS small_sales
FROM sales GROUP BY city ORDER BY city;
-- Result: Lisbon 0 and 2, Porto 2 and 0

-- Create a total row portably
SELECT city, SUM(amount) AS revenue FROM sales GROUP BY city
UNION ALL
SELECT 'All cities', SUM(amount) FROM sales
ORDER BY revenue;
-- Result: Lisbon 30, Porto 80, All cities 110

-- Weighted average
CREATE TABLE prices (price REAL, quantity INTEGER);
INSERT INTO prices VALUES (10, 1), (20, 9);
SELECT AVG(price), SUM(price * quantity) / SUM(quantity) FROM prices;
-- Result: simple average 15, weighted average 19
