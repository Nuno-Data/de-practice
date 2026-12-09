-- Late and Duplicate Data

-- Choose a wait from the distribution
CREATE TABLE lateness AS SELECT CASE WHEN range < 990 THEN 5 WHEN range < 999 THEN 120 ELSE 4320 END AS minutes FROM range(1000);

SELECT COUNT(*) FILTER (WHERE minutes <= 5) / 10.0 AS pct_in_5_min,
       COUNT(*) FILTER (WHERE minutes <= 120) / 10.0 AS pct_in_2_hours,
       MAX(minutes) / 1440 AS max_days
FROM lateness;
-- Result: 99.0 percent in 5 minutes, 99.9 percent in 2 hours, and the latest after 3 days. A 2-hour wait plus a correction process covers everything.
