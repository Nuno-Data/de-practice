-- Privacy and GDPR

-- Exclude users who withdrew consent
CREATE TABLE events AS SELECT * FROM (VALUES ('u1', 'view'), ('u2', 'view'), ('u3', 'buy')) AS t(user_id, action);
CREATE TABLE consent AS SELECT * FROM (VALUES ('u1', 'marketing', TRUE), ('u2', 'marketing', FALSE), ('u3', 'marketing', TRUE)) AS t(user_id, purpose, granted);
SELECT e.* FROM events e JOIN consent c ON e.user_id = c.user_id AND c.purpose = 'marketing' AND c.granted ORDER BY e.user_id;
-- Result: u1 and u3. User u2 is excluded from the marketing dataset.
