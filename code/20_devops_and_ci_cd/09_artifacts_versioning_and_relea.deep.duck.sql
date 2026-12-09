-- Artifacts, Versioning and Releases

-- Record code version and data snapshot per output
CREATE TABLE run_log AS SELECT * FROM (VALUES ('2026-12-03', '1.4.2', 'orders@v812'), ('2026-12-04', '1.5.0', 'orders@v820')) AS t(partition_day, code_version, input_snapshot);
SELECT code_version, input_snapshot FROM run_log WHERE partition_day = '2026-12-04';
-- Result: 1.5.0 and orders@v820. Enough to reproduce or explain that partition exactly.
