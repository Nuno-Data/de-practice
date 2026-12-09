-- Reducing Warehouse and Compute Costs

-- Partition filter saves scanning
CREATE TABLE events AS SELECT DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS day, i AS id FROM range(365000) t(i);
SELECT round(100.0 * count(*) FILTER (WHERE day >= DATE '2026-11-28') / count(*), 1) AS pct_read FROM events;
-- Result: 9.3. A query on the last 34 days reads under 10 percent of a partitioned table instead of all of it.
