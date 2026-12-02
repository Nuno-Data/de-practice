-- Row vs Columnar Storage

-- Warehouse: request only what you need
CREATE TABLE fact_orders (order_id INTEGER, city TEXT, total REAL, notes TEXT);
INSERT INTO fact_orders VALUES (1, 'Porto', 50, 'x'), (2, 'Lisbon', 20, 'y');
SELECT city, SUM(total) FROM fact_orders GROUP BY city ORDER BY city;
-- Result: Lisbon 20, Porto 50. A column store does not need to read notes.
