-- Import, Drift and Refactoring

-- SQL: drift report
CREATE TABLE code AS SELECT * FROM (VALUES ('bucket.raw', 'versioning', 'true'), ('bucket.raw', 'public_access', 'blocked'), ('dataset.marts', 'location', 'EU')) AS t(address, attr, value);
CREATE TABLE real AS SELECT * FROM (VALUES ('bucket.raw', 'versioning', 'true'), ('bucket.raw', 'public_access', 'allowed'), ('dataset.marts', 'location', 'EU')) AS t(address, attr, value);
SELECT c.address, c.attr, c.value AS in_code, r.value AS in_cloud FROM code c JOIN real r USING (address, attr) WHERE c.value <> r.value;
-- Result: bucket.raw, public_access, blocked in code, allowed in the cloud. Someone opened a bucket manually: revert it and find out why.
