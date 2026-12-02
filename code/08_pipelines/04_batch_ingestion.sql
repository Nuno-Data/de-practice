-- Batch Ingestion

-- SQL: extract one window
CREATE TABLE source_orders (id INTEGER, ordered_at TEXT, total REAL);
INSERT INTO source_orders VALUES (1, '2026-01-01 00:00:00', 20), (2, '2026-01-01 23:59:59', 30), (3, '2026-01-02 00:00:00', 40);
SELECT COUNT(*), SUM(total) FROM source_orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-01-02';
-- Result: 2 rows totaling 50

-- SQL: reconcile before publishing
CREATE TABLE batch_manifest (batch_id TEXT, expected_rows INTEGER, expected_total REAL);
CREATE TABLE staged_orders (batch_id TEXT, id INTEGER, total REAL);
INSERT INTO batch_manifest VALUES ('b1', 2, 50);
INSERT INTO staged_orders VALUES ('b1', 1, 20), ('b1', 2, 30);
SELECT m.batch_id,
    COUNT(s.id) = m.expected_rows AND SUM(s.total) = m.expected_total AS complete
FROM batch_manifest AS m LEFT JOIN staged_orders AS s ON s.batch_id = m.batch_id
GROUP BY m.batch_id, m.expected_rows, m.expected_total;
-- Result: b1 is complete.
