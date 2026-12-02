-- Grain and Fact Tables

-- SQL: transaction facts and an additive measure
CREATE TABLE fact_order_lines (
    order_id INTEGER, line_number INTEGER, quantity INTEGER, amount REAL,
    PRIMARY KEY (order_id, line_number)
);
INSERT INTO fact_order_lines VALUES (10, 1, 2, 40), (10, 2, 1, 10), (11, 1, 1, 20);
SELECT COUNT(DISTINCT order_id) AS orders, COUNT(*) AS lines, SUM(amount) AS sales
FROM fact_order_lines;
-- Result: 2 orders, 3 lines, 70 sales

-- SQL: handle a semi-additive measure
CREATE TABLE fact_stock (stock_date TEXT, product_id INTEGER, units INTEGER);
INSERT INTO fact_stock VALUES
    ('2026-01-30', 1, 8), ('2026-01-31', 1, 6),
    ('2026-01-30', 2, 4), ('2026-01-31', 2, 5);
SELECT SUM(units) AS month_end_units
FROM fact_stock
WHERE stock_date = (SELECT MAX(stock_date) FROM fact_stock);
-- Result: 11. Adding all four daily values would be wrong.

-- SQL: calculate a ratio from additive parts
CREATE TABLE fact_margin (sales REAL, profit REAL);
INSERT INTO fact_margin VALUES (100, 50), (900, 90);
SELECT ROUND(AVG(profit / sales), 3) AS wrong_average,
       ROUND(SUM(profit) / SUM(sales), 3) AS total_margin
FROM fact_margin;
-- Result: 0.3 is a simple average, while the overall margin is 0.14.

-- SQL: test declared grain
SELECT order_id, line_number, COUNT(*)
FROM fact_order_lines
GROUP BY order_id, line_number
HAVING COUNT(*) > 1;
-- Result: no rows means the declared grain is unique.
