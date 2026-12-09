-- Data Incidents and Root Cause Analysis

-- SQL: find when the problem started
CREATE TABLE loads AS SELECT * FROM (VALUES ('2026-12-01', 0.2), ('2026-12-02', 0.3), ('2026-12-03', 18.5), ('2026-12-04', 19.0)) AS t(day, null_pct);
SELECT MIN(day) AS first_bad FROM loads WHERE null_pct > 5;
-- Result: 2026-12-03. Then look at what changed that day.
