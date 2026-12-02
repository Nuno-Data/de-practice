-- Query Execution Order

-- Follow each step
CREATE TABLE orders (order_id INTEGER, city TEXT, status TEXT, total REAL);
INSERT INTO orders VALUES
    (1, 'Porto', 'paid', 50), (2, 'Porto', 'paid', 70),
    (3, 'Lisbon', 'paid', 80), (4, 'Lisbon', 'cancelled', 90);

SELECT city, SUM(total) AS revenue
FROM orders
WHERE status = 'paid'
GROUP BY city
HAVING SUM(total) > 100
ORDER BY revenue DESC
LIMIT 1;
-- Result: Porto 120

-- Filter a window result in an outer query
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC, order_id) AS rn
    FROM orders
)
SELECT city, order_id, total FROM ranked WHERE rn = 1 ORDER BY city;
-- Result: Lisbon order 4, Porto order 2

-- Reuse a calculation through a CTE
WITH priced AS (SELECT order_id, total * 1.23 AS gross FROM orders)
SELECT order_id, ROUND(gross, 2) FROM priced WHERE gross > 90 ORDER BY order_id;
-- Result: order 3 is 98.4, and order 4 is 110.7.
