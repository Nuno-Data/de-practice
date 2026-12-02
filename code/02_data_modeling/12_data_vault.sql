-- Data Vault

-- SQL: create and load a small vault
CREATE TABLE hub_customer (
    customer_hk TEXT PRIMARY KEY, customer_id TEXT NOT NULL UNIQUE,
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE hub_order (
    order_hk TEXT PRIMARY KEY, order_id TEXT NOT NULL UNIQUE,
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE link_customer_order (
    link_hk TEXT PRIMARY KEY,
    customer_hk TEXT NOT NULL REFERENCES hub_customer (customer_hk),
    order_hk TEXT NOT NULL REFERENCES hub_order (order_hk),
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE sat_customer (
    customer_hk TEXT NOT NULL REFERENCES hub_customer (customer_hk),
    load_date TEXT NOT NULL, hash_diff TEXT NOT NULL, city TEXT,
    record_source TEXT NOT NULL, PRIMARY KEY (customer_hk, load_date)
);
INSERT INTO hub_customer VALUES ('hc7', '7', '2026-01-01', 'shop');
INSERT INTO hub_order VALUES ('ho10', '10', '2026-01-01', 'shop');
INSERT INTO link_customer_order VALUES ('l1', 'hc7', 'ho10', '2026-01-01', 'shop');
INSERT INTO sat_customer VALUES
    ('hc7', '2026-01-01', 'a', 'Porto', 'shop'),
    ('hc7', '2026-03-01', 'b', 'Lisbon', 'shop');


-- SQL: get the latest customer attributes
WITH ranked AS (
    SELECT s.*, ROW_NUMBER() OVER (
        PARTITION BY customer_hk ORDER BY load_date DESC
    ) AS rn
    FROM sat_customer AS s
)
SELECT h.customer_id, r.city
FROM hub_customer AS h
JOIN ranked AS r ON r.customer_hk = h.customer_hk AND r.rn = 1;
-- Result: customer 7, Lisbon
