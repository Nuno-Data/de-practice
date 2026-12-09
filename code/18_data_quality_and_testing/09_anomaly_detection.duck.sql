-- Anomaly Detection

-- SQL: compare with the same weekday
CREATE TABLE counts AS SELECT DATE '2026-11-02' + INTERVAL (i) DAY AS day, CASE WHEN dayofweek(DATE '2026-11-02' + INTERVAL (i) DAY) IN (0, 6) THEN 300 ELSE 1000 END AS n FROM range(28) t(i);
UPDATE counts SET n = 320 WHERE day = DATE '2026-11-26';
SELECT CAST(day AS DATE) AS day, n FROM counts c WHERE n < 0.7 * (SELECT AVG(n) FROM counts h WHERE dayofweek(h.day) = dayofweek(c.day) AND h.day < c.day) ORDER BY day;
-- Result: 2026-11-26 with 320 rows. Weekends with 300 are normal and not reported.
