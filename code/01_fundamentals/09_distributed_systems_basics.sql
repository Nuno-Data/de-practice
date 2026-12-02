-- Distributed Systems Basics

-- SQL: an idempotent insert (SQLite and PostgreSQL)
CREATE TABLE payments (payment_id TEXT PRIMARY KEY, amount NUMERIC);
INSERT INTO payments VALUES ('p1', 25) ON CONFLICT (payment_id) DO NOTHING;
INSERT INTO payments VALUES ('p1', 25) ON CONFLICT (payment_id) DO NOTHING;
SELECT COUNT(*) FROM payments;
-- Result: 1
