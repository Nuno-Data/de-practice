-- Dimension Tables

-- SQL: handle an unknown member
CREATE TABLE dim_customer (customer_key INTEGER PRIMARY KEY, customer_id TEXT, name TEXT);
INSERT INTO dim_customer VALUES (-1, NULL, 'Unknown'), (1, 'C7', 'Ana');
CREATE TABLE stg_sales (order_id INTEGER, customer_id TEXT, amount REAL);
INSERT INTO stg_sales VALUES (10, 'C7', 20), (11, 'C99', 30);

SELECT s.order_id, COALESCE(c.customer_key, -1) AS customer_key
FROM stg_sales AS s
LEFT JOIN dim_customer AS c ON c.customer_id = s.customer_id
ORDER BY s.order_id;
-- Result: order 10 maps to 1, and order 11 maps to -1.

-- SQL: use date in two roles
CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, full_date TEXT);
CREATE TABLE fact_orders (order_id INTEGER, order_date_key INTEGER, ship_date_key INTEGER);
INSERT INTO dim_date VALUES (20260101, '2026-01-01'), (20260103, '2026-01-03');
INSERT INTO fact_orders VALUES (10, 20260101, 20260103);

SELECT f.order_id, od.full_date AS ordered, sd.full_date AS shipped
FROM fact_orders AS f
JOIN dim_date AS od ON od.date_key = f.order_date_key
JOIN dim_date AS sd ON sd.date_key = f.ship_date_key;
-- Result: order 10 was ordered on January 1 and shipped on January 3.

-- SQL: generate a date dimension (SQLite)
WITH RECURSIVE dates(day) AS (
    SELECT DATE('2026-01-01')
    UNION ALL
    SELECT DATE(day, '+1 day') FROM dates WHERE day < '2026-01-03'
)
SELECT CAST(STRFTIME('%Y%m%d', day) AS INTEGER) AS date_key, day,
       CASE WHEN STRFTIME('%w', day) IN ('0', '6') THEN 1 ELSE 0 END AS is_weekend
FROM dates;
-- Result: three dates, with January 3 marked as a weekend.
