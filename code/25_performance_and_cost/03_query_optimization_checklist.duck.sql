-- Query Optimization Checklist

-- SQL: see the plan with DuckDB
CREATE TABLE orders AS SELECT i AS id, i % 1000 AS customer_id, DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS order_date, (i % 97) * 1.5 AS amount FROM range(200000) t(i);
SELECT count(*) FROM orders WHERE order_date >= DATE '2026-12-01';
SELECT count(*) FROM orders WHERE year(order_date) = 2026 AND month(order_date) = 12;
-- Result: both return 16968. They return the same answer, but only the first is a simple range on the raw column, which partition pruning, zone maps and indexes can use. Use EXPLAIN ANALYZE to compare plans.

-- SQL: aggregate before joining
CREATE TABLE customers AS SELECT i AS customer_id, 'c' || i AS name FROM range(1000) t(i);
WITH totals AS (SELECT customer_id, sum(amount) AS total FROM orders GROUP BY customer_id) SELECT count(*), round(sum(total), 1) FROM totals JOIN customers USING (customer_id);
-- Result: (1000, 14399128.5). The join sees 1,000 rows instead of 200,000.

-- SQL: a join that multiplies rows
CREATE TABLE addr AS SELECT customer_id, 'home' AS kind FROM customers UNION ALL SELECT customer_id, 'work' FROM customers;
SELECT count(*) FROM orders o JOIN addr a USING (customer_id);
-- Result: 400000. Two addresses per customer doubled the orders. Check key uniqueness before joining.
