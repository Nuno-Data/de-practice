-- Warehouse Architecture and Layers

-- SQL: build layers
CREATE SCHEMA raw;
CREATE SCHEMA staging;
CREATE SCHEMA marts;
CREATE TABLE raw.orders AS SELECT * FROM (VALUES
    ('1', ' Porto ', '50', 1), ('1', 'Porto', '55', 2), ('2', 'LISBON', '20', 1)
) AS t(id, city, total, version);
CREATE VIEW staging.orders AS
SELECT CAST(id AS INTEGER) AS id, LOWER(TRIM(city)) AS city, CAST(total AS DECIMAL(10, 2)) AS total
FROM raw.orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
CREATE TABLE marts.city_sales AS
SELECT city, SUM(total) AS revenue FROM staging.orders GROUP BY city;
SELECT * FROM marts.city_sales ORDER BY city;
-- Result: lisbon 20.00, porto 55.00

-- SQL: trace counts through layers
SELECT (SELECT COUNT(*) FROM raw.orders) AS raw_rows,
       (SELECT COUNT(*) FROM staging.orders) AS staging_rows,
       (SELECT COUNT(*) FROM marts.city_sales) AS mart_rows;
-- Result: 3, 2, 2. The change from 3 to 2 is the removed older version.

-- SQL: reconcile the total
SELECT (SELECT SUM(total) FROM staging.orders) = (SELECT SUM(revenue) FROM marts.city_sales) AS balanced;
-- Result: true
