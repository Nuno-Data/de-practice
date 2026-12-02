-- Window Functions

-- Compare ranking functions
CREATE TABLE scores (name TEXT, score INTEGER);
INSERT INTO scores VALUES ('Ana', 100), ('Rui', 100), ('Eva', 90);
SELECT name,
    ROW_NUMBER() OVER (ORDER BY score DESC, name) AS row_num,
    RANK() OVER (ORDER BY score DESC) AS rank_num,
    DENSE_RANK() OVER (ORDER BY score DESC) AS dense_num
FROM scores ORDER BY score DESC, name;
-- Result: Eva has 3, 3 and 2.

-- Running total
CREATE TABLE sales (day TEXT, city TEXT, amount REAL);
INSERT INTO sales VALUES
    ('2026-01-01', 'Porto', 10), ('2026-01-02', 'Porto', 20), ('2026-01-03', 'Porto', 60),
    ('2026-01-01', 'Lisbon', 5), ('2026-01-02', 'Lisbon', 15);
SELECT city, day, SUM(amount) OVER (
    PARTITION BY city ORDER BY day
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_total
FROM sales ORDER BY city, day;
-- Result: Lisbon 5, 20. Porto 10, 30, 90.

-- Change from the previous day
SELECT city, day, amount - LAG(amount) OVER (PARTITION BY city ORDER BY day) AS change
FROM sales ORDER BY city, day;
-- Result: Lisbon null, 10. Porto null, 10, 40.

-- Moving average of three rows
SELECT day, AVG(amount) OVER (
    ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
) AS moving_average
FROM sales WHERE city = 'Porto' ORDER BY day;
-- Result: 10, 15, 30

-- Top row per group
SELECT city, day, amount FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, day) AS rn
    FROM sales
) AS x WHERE rn = 1 ORDER BY city;
-- Result: Lisbon 15, Porto 60

-- Use LAST_VALUE with a full frame
SELECT day, LAST_VALUE(amount) OVER (
    ORDER BY day ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
) AS final_amount
FROM sales WHERE city = 'Porto' ORDER BY day;
-- Result: 60 on every row
