-- Late and Duplicate Data

-- SQL: remove exact duplicates
CREATE TABLE events (event_id TEXT, event_time TEXT, amount REAL, ingested_at TEXT);
INSERT INTO events VALUES ('e1', '2026-01-01', 20, '10:00'), ('e1', '2026-01-01', 20, '10:05'), ('e2', '2026-01-01', 30, '10:06');
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at) AS rn FROM events
)
SELECT COUNT(*), SUM(amount) FROM ranked WHERE rn = 1;
-- Result: 2 events totaling 50

-- SQL: find conflicting duplicates
INSERT INTO events VALUES ('e2', '2026-01-01', 99, '10:07');
SELECT event_id, COUNT(DISTINCT amount) AS versions FROM events
GROUP BY event_id HAVING COUNT(DISTINCT amount) > 1;
-- Result: e2 has 2 versions.

-- SQL: recompute affected dates
CREATE TABLE late_orders (id INTEGER PRIMARY KEY, order_date TEXT, total REAL, ingested_date TEXT);
CREATE TABLE daily_sales (day TEXT PRIMARY KEY, total REAL);
INSERT INTO late_orders VALUES (1, '2026-01-01', 20, '2026-01-01'), (2, '2026-01-01', 30, '2026-01-03');
INSERT INTO daily_sales VALUES ('2026-01-01', 20);
WITH affected AS (SELECT DISTINCT order_date AS day FROM late_orders WHERE ingested_date = '2026-01-03'),
rebuilt AS (
    SELECT o.order_date AS day, SUM(o.total) AS total
    FROM late_orders AS o JOIN affected AS a ON a.day = o.order_date GROUP BY o.order_date
)
INSERT INTO daily_sales SELECT day, total FROM rebuilt WHERE true
ON CONFLICT (day) DO UPDATE SET total = excluded.total;
SELECT * FROM daily_sales;
-- Result: January 1 changes to 50.
