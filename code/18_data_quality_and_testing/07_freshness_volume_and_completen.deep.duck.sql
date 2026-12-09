-- Freshness, Volume and Completeness Checks

-- Expected arrivals with a calendar
CREATE TABLE expected AS SELECT s.store, CAST(d AS DATE) AS day FROM (VALUES ('S1'), ('S2'), ('S3')) AS s(store), generate_series(DATE '2026-12-01', DATE '2026-12-02', INTERVAL 1 DAY) AS g(d);
CREATE TABLE arrived AS SELECT * FROM (VALUES ('S1', DATE '2026-12-01'), ('S2', DATE '2026-12-01'), ('S3', DATE '2026-12-01'), ('S1', DATE '2026-12-02'), ('S3', DATE '2026-12-02')) AS t(store, day);
SELECT e.store, e.day FROM expected e LEFT JOIN arrived a USING (store, day) WHERE a.store IS NULL;
-- Result: S2 on 2026-12-02. The day's total would only be a third lower than usual.
