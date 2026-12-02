-- Batch vs Streaming

-- SQL: an incremental batch using a watermark
CREATE TABLE source_orders (order_id INTEGER, updated_at TEXT);
CREATE TABLE load_state (pipeline TEXT PRIMARY KEY, last_value TEXT);
INSERT INTO source_orders VALUES
    (1, '2026-01-01 09:00'), (2, '2026-01-02 09:00'), (3, '2026-01-03 09:00');
INSERT INTO load_state VALUES ('orders', '2026-01-01 23:59');

SELECT s.*
FROM source_orders AS s
JOIN load_state AS l ON l.pipeline = 'orders'
WHERE s.updated_at > l.last_value
ORDER BY s.updated_at;
-- Result: orders 2 and 3. Save the new watermark only after the load succeeds.
