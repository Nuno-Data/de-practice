-- Batch Ingestion

-- The commit that arrived late
CREATE TABLE src AS SELECT * FROM (VALUES (1, 100, 101), (2, 105, 106), (3, 104, 112)) AS t(id, updated_at, visible_at);

SELECT COUNT(*) AS first_run FROM src WHERE updated_at > 0 AND updated_at <= 110 AND visible_at <= 110;

SELECT COUNT(*) AS second_run_no_overlap FROM src WHERE updated_at > 110 AND visible_at <= 120;

SELECT COUNT(*) AS second_run_with_overlap FROM src WHERE updated_at > 110 - 20 AND visible_at <= 120;
-- Result: 2, then 0, then 3. Without overlap row 3 is lost for ever. With overlap, all are read again and deduplicated by key.
