-- Data Vault

-- Rebuild the state as of a date
CREATE TABLE sat AS SELECT * FROM (VALUES ('hc7', DATE '2026-01-01', 'Porto'), ('hc7', DATE '2026-03-01', 'Lisbon'), ('hc8', DATE '2026-02-01', 'Faro')) AS t(customer_hk, load_date, city);

SELECT customer_hk, city FROM sat
WHERE load_date <= DATE '2026-02-15'
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_hk ORDER BY load_date DESC) = 1
ORDER BY customer_hk;
-- Result: hc7 Porto and hc8 Faro, which is exactly what was known on February 15.
