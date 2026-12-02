-- Anatomy of a Data Pipeline

-- SQL: record every run
CREATE TABLE pipeline_runs (
    run_id TEXT PRIMARY KEY,
    status TEXT NOT NULL CHECK (status IN ('running', 'succeeded', 'failed')),
    rows_read INTEGER,
    rows_loaded INTEGER,
    rows_rejected INTEGER
);
INSERT INTO pipeline_runs (run_id, status) VALUES ('r1', 'running');
UPDATE pipeline_runs
SET status = 'succeeded', rows_read = 10, rows_loaded = 9, rows_rejected = 1
WHERE run_id = 'r1';
SELECT run_id, rows_read = rows_loaded + rows_rejected AS balanced FROM pipeline_runs;
-- Result: r1 is balanced, because 10 equals 9 plus 1.
