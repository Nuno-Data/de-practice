-- Snowflake Essentials

-- SQL: query semi-structured JSON (DuckDB practice)
CREATE TABLE raw_events AS SELECT '{"order_id":10,"customer":{"city":"Porto"}}'::JSON AS body;
SELECT json_extract_string(body, '$.customer.city') AS city FROM raw_events;
-- Result: Porto. Snowflake uses VARIANT paths instead.
