-- Auditing and Compliance

-- SQL: who read sensitive tables
CREATE TABLE access_log AS SELECT * FROM (VALUES ('ana', 'customers', TIMESTAMP '2026-12-03 10:00'), ('svc_etl', 'customers', TIMESTAMP '2026-12-03 02:00'), ('rui', 'customers', TIMESTAMP '2026-12-03 23:40'), ('rui', 'sales', TIMESTAMP '2026-12-03 11:00')) AS t(usr, tbl, ts);
SELECT usr, ts FROM access_log WHERE tbl = 'customers' AND usr NOT LIKE 'svc_%' AND (hour(ts) < 7 OR hour(ts) > 20);
-- Result: rui at 23:40
