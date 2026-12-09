-- Data Catalogs and Metadata

-- SQL: technical metadata from information_schema
CREATE TABLE orders (id INTEGER, amount DECIMAL(10, 2), created_at TIMESTAMP);
SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'orders' ORDER BY ordinal_position;
-- Result: id INTEGER, amount DECIMAL(10,2), created_at TIMESTAMP

-- SQL: comments as business metadata
COMMENT ON TABLE orders IS 'One row per order. Amount in EUR incl. VAT.';
SELECT comment FROM duckdb_tables() WHERE table_name = 'orders';
-- Result: One row per order. Amount in EUR incl. VAT.
