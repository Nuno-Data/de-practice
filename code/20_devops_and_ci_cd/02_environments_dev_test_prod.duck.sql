-- Environments: Dev, Test, Prod

-- SQL: a zero-copy style development sample
CREATE TABLE prod_orders AS SELECT range AS id, range % 100 AS customer_id, range * 1.5 AS amount FROM range(100000);
CREATE TABLE dev_orders AS SELECT * FROM prod_orders USING SAMPLE 1 PERCENT (bernoulli, 42);
SELECT COUNT(*) BETWEEN 800 AND 1200 AS about_one_percent FROM dev_orders;
-- Result: true. A repeatable 1 percent sample with a fixed seed.
