-- Design: Lakehouse on the Cloud

-- SQL: time travel style query on snapshots
CREATE TABLE snapshots AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-12-03 23:00', 1000), (2, TIMESTAMP '2026-12-04 01:00', 1250), (3, TIMESTAMP '2026-12-04 02:00', 900)) AS t(snapshot_id, committed_at, row_count);
SELECT snapshot_id, row_count FROM snapshots WHERE committed_at <= TIMESTAMP '2026-12-04 01:30' ORDER BY committed_at DESC LIMIT 1;
-- Result: snapshot 2 with 1250 rows: what the table looked like before the bad load at 02:00.
