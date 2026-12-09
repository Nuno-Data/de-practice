-- Practice Platforms and Datasets

-- SQL: generate a practice dataset when no real one is available
CREATE TABLE orders AS SELECT i AS order_id, 1 + i % 500 AS customer_id, DATE '2026-01-01' + CAST(i % 334 AS INTEGER) AS order_date, round(5 + (i * 37 % 1000) / 10.0, 2) AS amount, CASE WHEN i % 50 = 0 THEN NULL ELSE ['web', 'app', 'store'][1 + i % 3] END AS channel FROM range(20000) t(i);
INSERT INTO orders SELECT * FROM orders WHERE order_id % 400 = 0;
SELECT count(*) AS rows_total, count(DISTINCT order_id) AS unique_orders, count(*) FILTER (WHERE channel IS NULL) AS null_channel FROM orders;
-- Result: (20050, 20000, 450). The 50 duplicated orders all have a NULL channel too, so NULLs rise from 400 to 450. Synthetic data with deliberate duplicates and NULLs is perfect for practicing deduplication and data quality checks.
