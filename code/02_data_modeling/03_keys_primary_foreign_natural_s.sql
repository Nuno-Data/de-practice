-- Keys: Primary, Foreign, Natural, Surrogate

-- SQL: separate business and surrogate keys
CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id TEXT NOT NULL,
    source_system TEXT NOT NULL,
    name TEXT NOT NULL,
    UNIQUE (source_system, customer_id)
);
INSERT INTO dim_customer VALUES (101, '7', 'shop', 'Ana'), (102, '7', 'crm', 'Rui');
SELECT customer_key, source_system, customer_id FROM dim_customer ORDER BY customer_key;
-- Result: ID 7 can exist safely in two source systems. A dimension that keeps history would also need version dates in the unique key.

-- SQL: test for duplicates, nulls and orphans
CREATE TABLE stg_customers (customer_id INTEGER);
CREATE TABLE stg_orders (order_id INTEGER, customer_id INTEGER);
INSERT INTO stg_customers VALUES (1), (2), (2), (NULL);
INSERT INTO stg_orders VALUES (10, 1), (11, 99);

SELECT customer_id, COUNT(*) FROM stg_customers
WHERE customer_id IS NOT NULL
GROUP BY customer_id HAVING COUNT(*) > 1;

SELECT COUNT(*) AS null_keys FROM stg_customers WHERE customer_id IS NULL;

SELECT o.order_id
FROM stg_orders AS o
LEFT JOIN stg_customers AS c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;
-- Result: duplicate ID 2, one null key, and orphan order 11
