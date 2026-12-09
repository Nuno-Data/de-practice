-- Design: Batch Analytics Platform

-- Lookback window for late updates
CREATE TABLE src AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-12-03 23:50', 'paid'), (2, TIMESTAMP '2026-12-04 00:10', 'paid'), (1, TIMESTAMP '2026-12-04 01:00', 'refunded')) AS t(order_id, updated_at, status);
CREATE TABLE tgt AS SELECT * FROM src WHERE updated_at < TIMESTAMP '2026-12-04 00:00';
SET VARIABLE last_run = TIMESTAMP '2026-12-04 00:00';
CREATE TABLE batch AS SELECT * FROM src WHERE updated_at >= getvariable('last_run') - INTERVAL 2 HOUR QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
DELETE FROM tgt WHERE order_id IN (SELECT order_id FROM batch);
INSERT INTO tgt SELECT * FROM batch;
SELECT order_id, status FROM tgt ORDER BY order_id;
-- Result: order 1 refunded, order 2 paid. The overlapping window catches changes that commit late, and deleting by key before inserting keeps reruns idempotent.
