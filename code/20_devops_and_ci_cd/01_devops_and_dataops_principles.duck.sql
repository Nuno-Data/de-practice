-- DevOps and DataOps Principles

-- SQL: lead time from commit to production
CREATE TABLE changes AS SELECT * FROM (VALUES ('c1', TIMESTAMP '2026-12-01 09:00', TIMESTAMP '2026-12-01 15:00'), ('c2', TIMESTAMP '2026-12-02 10:00', TIMESTAMP '2026-12-04 10:00')) AS t(id, committed, deployed);
SELECT MEDIAN(date_diff('hour', committed, deployed)) AS median_hours FROM changes;
-- Result: 27 hours, the median of 6 and 48
