-- Databricks SQL

-- SQL: business metric in DuckDB
CREATE TABLE orders AS SELECT * FROM (VALUES
    (DATE '2026-01-01', 'paid', 50), (DATE '2026-01-01', 'cancelled', 20), (DATE '2026-01-02', 'paid', 70)
) AS t(day, status, total);
CREATE VIEW daily_revenue AS SELECT day, SUM(CASE WHEN status = 'paid' THEN total ELSE 0 END) AS revenue FROM orders GROUP BY day;
SELECT revenue FROM daily_revenue ORDER BY day;
-- Result: 50, then 70

-- SQL: top row per group
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 'Book', 50), ('Porto', 'Pen', 20), ('Lisbon', 'Book', 30)) AS t(city, product, amount);
SELECT city, product FROM sales
QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, product) = 1
ORDER BY city;
-- Result: Book for Lisbon and Porto

-- SQL: alert condition
SELECT COUNT(*) AS invalid_days FROM daily_revenue WHERE revenue < 0;
-- Result: 0. An alert could trigger when this exceeds zero.
