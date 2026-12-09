-- Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric

-- Integer division changes between systems
SELECT 1 / 2 AS duckdb_division, 1 // 2 AS integer_division, CAST(1 AS DECIMAL(10, 2)) / 2 AS explicit_division;
-- Result: 0.5, 0 and 0.5. Redshift and PostgreSQL return 0 for 1 / 2, while BigQuery and Snowflake return 0.5.
