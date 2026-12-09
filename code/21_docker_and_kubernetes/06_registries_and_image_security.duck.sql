-- Registries and Image Security

-- SQL: which running images contain a vulnerable package
CREATE TABLE sbom AS SELECT * FROM (VALUES ('etl@sha256:aa', 'openssl', '3.0.13'), ('etl@sha256:bb', 'openssl', '3.0.15'), ('api@sha256:cc', 'openssl', '3.0.13')) AS t(image, package, version);
SELECT image FROM sbom WHERE package = 'openssl' AND version = '3.0.13' ORDER BY image;
-- Result: api@sha256:cc and etl@sha256:aa. With SBOMs this answer takes seconds.
