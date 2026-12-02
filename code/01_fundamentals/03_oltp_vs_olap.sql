-- OLTP vs OLAP

-- SQL: an OLTP transaction that transfers money
CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY,
    balance NUMERIC NOT NULL CHECK (balance >= 0)
);
INSERT INTO accounts VALUES (1, 100), (2, 50);

BEGIN;
UPDATE accounts SET balance = balance - 30 WHERE account_id = 1;
UPDATE accounts SET balance = balance + 30 WHERE account_id = 2;
COMMIT;

SELECT * FROM accounts ORDER BY account_id;
-- Result: balances are 70 and 80. Both updates are committed together.

-- SQL: an OLAP query with a share of total
CREATE TABLE fact_orders (region TEXT, order_date TEXT, total REAL);
INSERT INTO fact_orders VALUES
    ('North', '2026-01-05', 100), ('North', '2026-02-10', 200),
    ('South', '2026-01-20', 100);

SELECT
    region,
    SUM(total) AS revenue,
    ROUND(100.0 * SUM(total) / SUM(SUM(total)) OVER (), 1) AS pct
FROM fact_orders
GROUP BY region
ORDER BY region;
-- Result: North 300 (75.0%), South 100 (25.0%)
