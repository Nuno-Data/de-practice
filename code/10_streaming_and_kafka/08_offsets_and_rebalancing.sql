-- Offsets and Rebalancing

-- SQL: store offsets with output
CREATE TABLE output_rows (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE consumer_offsets (topic TEXT, partition_id INTEGER, next_offset INTEGER, PRIMARY KEY (topic, partition_id));
BEGIN;
INSERT INTO output_rows VALUES (10, 50) ON CONFLICT DO NOTHING;
INSERT INTO consumer_offsets VALUES ('orders', 0, 11)
ON CONFLICT (topic, partition_id) DO UPDATE SET next_offset = excluded.next_offset
WHERE excluded.next_offset > consumer_offsets.next_offset;
COMMIT;
SELECT next_offset FROM consumer_offsets;
-- Result: 11. Also prevent an older owner from writing after reassignment.
