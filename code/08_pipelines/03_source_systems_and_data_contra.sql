-- Source Systems and Data Contracts

-- SQL: profile a source
CREATE TABLE source_customers (id INTEGER, email TEXT, updated_at TEXT);
INSERT INTO source_customers VALUES (1, 'ana@example.com', '2026-01-02'), (2, NULL, '2026-01-01'), (2, 'rui@example.com', '2026-01-03');
SELECT COUNT(*) AS row_count, COUNT(DISTINCT id) AS ids,
       SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) AS missing_email,
       MAX(updated_at) AS latest
FROM source_customers;
-- Result: 3 rows, 2 IDs, 1 missing email, latest 2026-01-03
