-- Data Architecture Patterns: Lambda, Kappa, Data Mesh

-- SQL: combine Lambda batch and speed results
CREATE TABLE batch_sales (sales_date TEXT, revenue REAL);
CREATE TABLE speed_sales (sales_date TEXT, revenue REAL);
INSERT INTO batch_sales VALUES ('2026-01-01', 100), ('2026-01-02', 120);
INSERT INTO speed_sales VALUES ('2026-01-02', 118), ('2026-01-03', 40);

SELECT sales_date, revenue, 'batch' AS source FROM batch_sales
UNION ALL
SELECT s.sales_date, s.revenue, 'speed'
FROM speed_sales AS s
WHERE NOT EXISTS (
    SELECT 1 FROM batch_sales AS b WHERE b.sales_date = s.sales_date
)
ORDER BY sales_date;
-- Result: corrected batch values win for January 1 and 2. January 3 comes from the speed path.
