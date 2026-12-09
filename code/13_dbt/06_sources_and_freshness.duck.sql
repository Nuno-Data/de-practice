-- Sources and Freshness

-- One stopped segment hides in the maximum
CREATE OR REPLACE TABLE raw_sales AS SELECT * FROM (VALUES
    ('north', TIMESTAMP '2026-01-10 11:50'), ('south', TIMESTAMP '2026-01-10 11:55'), ('west', TIMESTAMP '2026-01-08 09:00')
) AS t(shop, loaded_at);
SELECT date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-01-10 12:00') AS overall_minutes FROM raw_sales;
SELECT shop, date_diff('hour', MAX(loaded_at), TIMESTAMP '2026-01-10 12:00') AS hours_old
FROM raw_sales GROUP BY shop HAVING hours_old > 6;
-- Result: 5 minutes overall, while west is 51 hours old.
