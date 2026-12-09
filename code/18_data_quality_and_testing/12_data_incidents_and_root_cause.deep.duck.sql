-- Data Incidents and Root Cause Analysis

-- Detected by users or by monitoring
CREATE TABLE incidents AS SELECT * FROM (VALUES (1, 'user', 9.0), (2, 'monitor', 0.5), (3, 'monitor', 1.0), (4, 'user', 30.0)) AS t(id, detected_by, hours_to_detect);
SELECT detected_by, COUNT(*) AS n, AVG(hours_to_detect) AS avg_hours FROM incidents GROUP BY detected_by ORDER BY detected_by;
-- Result: monitor 2 at 0.75 hours, user 2 at 19.5 hours. Users finding problems is the costly path.
