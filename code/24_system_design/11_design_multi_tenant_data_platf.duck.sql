-- Design: Multi-Tenant Data Platform

-- SQL: row-level security by tenant
CREATE TABLE events AS SELECT * FROM (VALUES ('acme', 1), ('acme', 2), ('globex', 3)) AS t(tenant_id, event_id);
SET VARIABLE current_tenant = 'acme';
CREATE VIEW my_events AS SELECT * FROM events WHERE tenant_id = getvariable('current_tenant');
SELECT COUNT(*) FROM my_events;
-- Result: 2. Consumers query the view, never the base table, so the tenant filter cannot be forgotten.
