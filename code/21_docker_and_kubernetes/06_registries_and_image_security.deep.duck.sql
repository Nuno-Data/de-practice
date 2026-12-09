-- Registries and Image Security

-- Prioritizing findings
CREATE TABLE findings AS SELECT * FROM (VALUES ('etl', 'openssl', 'CRITICAL', true, true), ('etl', 'perl', 'HIGH', true, false), ('api', 'curl', 'CRITICAL', false, true), ('old', 'glibc', 'CRITICAL', true, false)) AS t(image, package, severity, fix_available, running);
SELECT image, package FROM findings WHERE severity = 'CRITICAL' AND fix_available AND running;
-- Result: etl and openssl. The one finding to fix today: critical, fixable, and in a running image.
