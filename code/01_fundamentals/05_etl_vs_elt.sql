-- ETL vs ELT

-- SQL: ELT that cleans inside the target
CREATE TABLE raw_orders (order_id TEXT, currency TEXT, total TEXT, loaded_at TEXT);
INSERT INTO raw_orders VALUES
    ('1', ' eur ', '20.00', '2026-01-01'),
    ('1', 'EUR',   '25.00', '2026-01-02'),
    ('2', 'usd',   '10.00', '2026-01-01');

WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY order_id ORDER BY loaded_at DESC
    ) AS rn
    FROM raw_orders
)
SELECT
    CAST(order_id AS INTEGER) AS order_id,
    UPPER(TRIM(currency)) AS currency,
    CAST(total AS REAL) AS total
FROM ranked
WHERE rn = 1
ORDER BY order_id;
-- Result: order 1 is EUR 25 and order 2 is USD 10.
