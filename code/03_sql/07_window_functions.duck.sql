-- Window Functions

-- The default frame in action
CREATE TABLE sales AS SELECT * FROM (VALUES (1, DATE '2026-01-01', 10), (2, DATE '2026-01-02', 20), (3, DATE '2026-01-02', 30)) AS t(id, day, amount);

SELECT id,
    SUM(amount) OVER (ORDER BY day) AS default_frame,
    SUM(amount) OVER (ORDER BY day, id ROWS UNBOUNDED PRECEDING) AS explicit_rows
FROM sales ORDER BY id;
-- Result: default 10, 60, 60 and explicit 10, 30, 60
