-- Types of Data Tests

-- SQL: a test returns failing rows
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 50.0, 'card'), (2, -5.0, 'card'), (3, 20.0, 'cash'), (3, 20.0, 'cash')) AS t(id, amount, method);
SELECT 'negative_amount' AS test, COUNT(*) AS failures FROM payments WHERE amount < 0 UNION ALL SELECT 'duplicate_id', COUNT(*) FROM (SELECT id FROM payments GROUP BY id HAVING COUNT(*) > 1) ORDER BY test;
-- Result: duplicate_id 1, negative_amount 1. Zero rows means pass.
