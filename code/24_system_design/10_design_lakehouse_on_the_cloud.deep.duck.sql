-- Design: Lakehouse on the Cloud

-- Partition pruning on date
CREATE TABLE events AS SELECT DATE '2026-01-01' + INTERVAL (i % 365) DAY AS event_date, i AS id FROM range(365000) t(i);
SELECT COUNT(DISTINCT event_date) AS partitions_total, COUNT(DISTINCT event_date) FILTER (WHERE event_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-07') AS partitions_read FROM events;
-- Result: 365 partitions in total, 7 read for a one-week query: about 2 percent of the data is scanned.
