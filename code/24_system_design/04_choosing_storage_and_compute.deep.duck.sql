-- Choosing Storage and Compute

-- Row versus column layout for an aggregate
CREATE TABLE orders AS SELECT i AS order_id, i % 1000 AS customer_id, (i % 97) * 1.5 AS amount, repeat('x', 200) AS payload FROM range(100000) t(i);
SELECT COUNT(DISTINCT customer_id) AS customers, round(SUM(amount), 1) AS total FROM orders;
-- Result: 1000 customers and 7199527.5 in total. A columnar engine reads only customer_id and amount, never the 200-byte payload column.
