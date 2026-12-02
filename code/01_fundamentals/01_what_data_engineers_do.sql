-- What Data Engineers Do

-- SQL: check quality before publishing
CREATE TABLE clean_orders (order_id INTEGER, order_date TEXT, status TEXT, order_total REAL);
INSERT INTO clean_orders VALUES
    (1, '2026-01-01', 'completed', 20.0),
    (2, '2026-01-01', 'completed', 30.0),
    (2, '2026-01-01', 'completed', 30.0),
    (3, '2026-01-02', 'cancelled', 15.0);

SELECT order_id, COUNT(*) AS copies
FROM clean_orders
GROUP BY order_id
HAVING COUNT(*) > 1;
-- Result: order 2 appears twice, so the load should stop or remove the duplicate.
