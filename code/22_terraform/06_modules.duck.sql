-- Modules

-- SQL: which configurations use an old module version
CREATE TABLE usage AS SELECT * FROM (VALUES ('ingest', 'gcs-lake-bucket', 'v2.3.0'), ('marts', 'gcs-lake-bucket', 'v1.8.0'), ('ml', 'gcs-lake-bucket', 'v2.1.0')) AS t(config, module, version);
SELECT config, version FROM usage WHERE CAST(split_part(substr(version, 2), '.', 1) AS INTEGER) < 2;
-- Result: marts and v1.8.0. One configuration is still on the old major version.
