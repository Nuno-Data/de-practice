-- Data Observability

-- Metadata-only freshness for many tables
CREATE TABLE table_meta AS SELECT * FROM (VALUES ('fct.sales', TIMESTAMP '2026-12-04 07:50', 120), ('dim.store', TIMESTAMP '2026-12-01 02:00', 1440), ('stg.orders', TIMESTAMP '2026-12-04 08:30', 60)) AS t(name, last_modified, max_age_min);
SELECT name FROM table_meta WHERE date_diff('minute', last_modified, TIMESTAMP '2026-12-04 09:00') > max_age_min;
-- Result: dim.store. One query over metadata checks every table without reading data.
