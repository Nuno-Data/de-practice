-- Project 1: API to Warehouse Batch Pipeline

-- SQL: idempotent load with MERGE
CREATE TABLE stg_trips (trip_id INTEGER PRIMARY KEY, day DATE, minutes INTEGER, updated_at TIMESTAMP);
CREATE TABLE batch AS SELECT * FROM (VALUES (1, DATE '2026-12-01', 12, TIMESTAMP '2026-12-01 08:00'), (2, DATE '2026-12-01', 30, TIMESTAMP '2026-12-01 09:00')) AS t(trip_id, day, minutes, updated_at);
MERGE INTO stg_trips t USING batch s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
MERGE INTO stg_trips t USING batch s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
INSERT INTO batch VALUES (2, DATE '2026-12-01', 35, TIMESTAMP '2026-12-02 07:00');
MERGE INTO stg_trips t USING (SELECT * FROM batch QUALIFY row_number() OVER (PARTITION BY trip_id ORDER BY updated_at DESC) = 1) s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
SELECT count(*), sum(minutes) FROM stg_trips;
-- Result: (2, 47). Running the same batch twice changes nothing, and the late correction for trip 2 (30 to 35 minutes) is applied. The batch is deduplicated first, because MERGE fails or behaves unpredictably when two source rows match one target row.
