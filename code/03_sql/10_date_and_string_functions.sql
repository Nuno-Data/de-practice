-- Date and String Functions

-- Dates in SQLite
SELECT DATE('2026-01-31', '+1 day') AS next_day,
       DATE('2026-02-18', 'start of month') AS month_start,
       CAST(JULIANDAY('2026-03-01') - JULIANDAY('2026-02-01') AS INTEGER) AS days;
-- Result: 2026-02-01, 2026-02-01, 28

-- Aggregate by month (SQLite)
CREATE TABLE sales (sold_at TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-05', 10), ('2026-01-20', 20), ('2026-02-01', 5);
SELECT STRFTIME('%Y-%m', sold_at) AS month, SUM(amount)
FROM sales GROUP BY month ORDER BY month;
-- Result: 2026-01 is 30, and 2026-02 is 5.

-- Clean text
SELECT LOWER(TRIM('  Ana@Example.COM ')) AS email,
       REPLACE('AB-123', '-', '') AS code,
       SUBSTR('2026-INV', 1, 4) AS year;
-- Result: ana@example.com, AB123, 2026

-- Split an email (SQLite)
SELECT SUBSTR(email, 1, INSTR(email, '@') - 1) AS local_part,
       SUBSTR(email, INSTR(email, '@') + 1) AS domain
FROM (SELECT 'ana@example.com' AS email) AS x;
-- Result: ana and example.com

-- Combine values in a chosen order (SQLite)
SELECT GROUP_CONCAT(name, ', ' ORDER BY name)
FROM (SELECT 'Rui' AS name UNION ALL SELECT 'Ana') AS x;
-- Result: Ana, Rui
