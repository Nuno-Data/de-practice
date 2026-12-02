-- Common Patterns: Deduplication, Gaps and Islands, Running Totals

-- Keep the latest row
CREATE TABLE raw_users (id INTEGER, city TEXT, updated_at TEXT);
INSERT INTO raw_users VALUES (1, 'Porto', '2026-01-01'), (1, 'Lisbon', '2026-02-01'), (2, 'Faro', '2026-01-01');
SELECT id, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) AS rn FROM raw_users
) AS x WHERE rn = 1 ORDER BY id;
-- Result: 1 Lisbon, 2 Faro

-- Find numeric gaps
CREATE TABLE invoices (id INTEGER);
INSERT INTO invoices VALUES (1), (2), (5), (6), (9);
SELECT id + 1 AS gap_start, next_id - 1 AS gap_end
FROM (SELECT id, LEAD(id) OVER (ORDER BY id) AS next_id FROM invoices) AS x
WHERE next_id - id > 1 ORDER BY id;
-- Result: 3 to 4, 7 to 8

-- Find consecutive islands
WITH numbered AS (
    SELECT id, id - ROW_NUMBER() OVER (ORDER BY id) AS island FROM invoices
)
SELECT MIN(id) AS island_start, MAX(id) AS island_end
FROM numbered GROUP BY island ORDER BY island_start;
-- Result: 1 to 2, 5 to 6, 9 to 9

-- Find login streaks (SQLite)
CREATE TABLE logins (user_id INTEGER, day TEXT);
INSERT INTO logins VALUES (1, '2026-01-01'), (1, '2026-01-02'), (1, '2026-01-04');
WITH marked AS (
    SELECT user_id, day,
        JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS island
    FROM (SELECT DISTINCT user_id, day FROM logins) AS x
)
SELECT user_id, MIN(day), MAX(day), COUNT(*) AS days
FROM marked GROUP BY user_id, island ORDER BY MIN(day);
-- Result: a 2-day streak and a 1-day streak

-- Running total and share
CREATE TABLE sales (day TEXT, amount REAL);
INSERT INTO sales VALUES ('2026-01-01', 20), ('2026-01-02', 30), ('2026-01-03', 50);
SELECT day,
    SUM(amount) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) AS running_total,
    100.0 * amount / SUM(amount) OVER () AS pct
FROM sales ORDER BY day;
-- Result: running totals 20, 50, 100 and shares 20, 30, 50

-- Build sessions with a 30-minute gap (SQLite)
CREATE TABLE clicks (user_id INTEGER, clicked_at TEXT);
INSERT INTO clicks VALUES
    (1, '2026-01-01 10:00:00'), (1, '2026-01-01 10:10:00'), (1, '2026-01-01 11:00:00');
WITH marked AS (
    SELECT *, CASE
        WHEN STRFTIME('%s', clicked_at) - STRFTIME('%s', LAG(clicked_at) OVER (
            PARTITION BY user_id ORDER BY clicked_at
        )) <= 1800 THEN 0 ELSE 1 END AS starts_session
    FROM clicks
)
SELECT clicked_at, SUM(starts_session) OVER (
    PARTITION BY user_id ORDER BY clicked_at ROWS UNBOUNDED PRECEDING
) AS session_number
FROM marked ORDER BY clicked_at;
-- Result: sessions 1, 1, 2

-- Pivot status counts
CREATE TABLE orders (city TEXT, status TEXT);
INSERT INTO orders VALUES ('Porto', 'paid'), ('Porto', 'new'), ('Lisbon', 'paid');
SELECT city,
    SUM(CASE WHEN status = 'paid' THEN 1 ELSE 0 END) AS paid,
    SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_orders
FROM orders GROUP BY city ORDER BY city;
-- Result: Lisbon 1 and 0, Porto 1 and 1

-- Merge overlapping date ranges
CREATE TABLE ranges (start_day TEXT, end_day TEXT);
INSERT INTO ranges VALUES ('2026-01-01', '2026-01-05'), ('2026-01-04', '2026-01-08'), ('2026-01-10', '2026-01-12');
WITH marked AS (
    SELECT *, CASE WHEN start_day <= MAX(end_day) OVER (
        ORDER BY start_day, end_day ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
    ) THEN 0 ELSE 1 END AS starts_group
    FROM ranges
), grouped AS (
    SELECT *, SUM(starts_group) OVER (
        ORDER BY start_day, end_day ROWS UNBOUNDED PRECEDING
    ) AS group_id FROM marked
)
SELECT MIN(start_day), MAX(end_day) FROM grouped GROUP BY group_id ORDER BY group_id;
-- Result: January 1 to 8, and January 10 to 12
