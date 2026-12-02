-- File and Object Storage Ingestion

-- SQL: process each file version once
CREATE TABLE file_ledger (path TEXT, version TEXT, status TEXT, PRIMARY KEY (path, version));
INSERT INTO file_ledger VALUES ('orders.csv', 'v1', 'done') ON CONFLICT DO NOTHING;
INSERT INTO file_ledger VALUES ('orders.csv', 'v1', 'done') ON CONFLICT DO NOTHING;
INSERT INTO file_ledger VALUES ('orders.csv', 'v2', 'done') ON CONFLICT DO NOTHING;
SELECT COUNT(*) FROM file_ledger;
-- Result: 2. Commit data and ledger state together.
