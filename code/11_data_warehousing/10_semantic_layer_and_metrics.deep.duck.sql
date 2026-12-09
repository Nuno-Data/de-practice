-- Semantic Layer and Metrics

-- Rates and the changing mix
CREATE OR REPLACE TABLE rates AS SELECT * FROM (VALUES
    ('2025', 'web', 900, 90), ('2025', 'store', 100, 50),
    ('2026', 'web', 1800, 198), ('2026', 'store', 100, 55)
) AS t(yr, channel, visits, orders);
SELECT channel, ROUND(MAX(CASE WHEN yr = '2025' THEN orders / visits END), 3) AS y2025,
    ROUND(MAX(CASE WHEN yr = '2026' THEN orders / visits END), 3) AS y2026
FROM rates GROUP BY channel ORDER BY channel;
SELECT yr, ROUND(SUM(orders) / SUM(visits), 3) AS total_rate FROM rates GROUP BY yr ORDER BY yr;
-- Result: store rises from 0.5 to 0.55 and web from 0.1 to 0.11, while the total falls from 0.14 to 0.133.

-- A balance is semi-additive
CREATE OR REPLACE TABLE balances AS SELECT * FROM (VALUES
    (1, DATE '2026-01-30', 100), (1, DATE '2026-01-31', 120),
    (2, DATE '2026-01-30', 50), (2, DATE '2026-01-31', 50)
) AS t(account, day, balance);
SELECT SUM(balance) AS wrong FROM balances;
SELECT SUM(balance) AS month_end FROM balances WHERE day = (SELECT MAX(day) FROM balances);
-- Result: 320 is wrong, and 170 is the month-end balance.
