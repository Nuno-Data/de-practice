-- Choosing Storage and Compute

-- SQL: columnar scans read only needed columns
CREATE TABLE widths AS SELECT * FROM (VALUES ('order_id', 8), ('customer_id', 8), ('amount', 8), ('status', 10), ('payload_json', 2000)) AS t(col, bytes);
SELECT SUM(bytes) AS row_store_bytes, SUM(bytes) FILTER (WHERE col IN ('customer_id', 'amount')) AS column_store_bytes FROM widths;
-- Result: 2034 and 16 bytes per row for SUM(amount) GROUP BY customer_id. The columnar engine skips the wide payload.
