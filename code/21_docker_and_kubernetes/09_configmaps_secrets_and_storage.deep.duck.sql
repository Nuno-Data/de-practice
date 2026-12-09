-- ConfigMaps, Secrets and Storage

-- Who can read the secret
CREATE TABLE grants AS SELECT * FROM (VALUES ('team-a', 'data', 'create', 'pods'), ('ci', 'data', 'get', 'secrets'), ('analyst', 'data', 'get', 'configmaps')) AS t(subject, namespace, verb, resource);
SELECT subject, 'can read secrets' AS risk FROM grants WHERE namespace = 'data' AND ((verb IN ('get', 'list') AND resource = 'secrets') OR (verb = 'create' AND resource = 'pods')) ORDER BY subject;
-- Result: ci and team-a. Creating pods in a namespace is enough to mount and read its Secrets, so audit both permissions.
