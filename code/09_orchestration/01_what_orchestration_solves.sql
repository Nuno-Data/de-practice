-- What Orchestration Solves

-- SQL: record orchestration state
CREATE TABLE task_runs (
    run_id TEXT, task_id TEXT, attempt INTEGER, status TEXT,
    PRIMARY KEY (run_id, task_id, attempt)
);
INSERT INTO task_runs VALUES ('r1', 'load', 1, 'failed'), ('r1', 'load', 2, 'success');
SELECT task_id, status FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY run_id, task_id ORDER BY attempt DESC) AS rn
    FROM task_runs
) AS x WHERE rn = 1;
-- Result: load succeeded on its latest attempt.
