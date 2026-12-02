-- The Data Engineering Lifecycle

-- SQL: ingest, transform and serve
CREATE TABLE raw_events (event_id TEXT, order_id INTEGER, event_type TEXT, event_at TEXT);
INSERT INTO raw_events VALUES
    ('e1', 10, 'placed',    '2026-01-01 12:00:00'),
    ('e2', 10, 'delivered', '2026-01-01 12:35:00'),
    ('e2', 10, 'delivered', '2026-01-01 12:35:00'),
    ('e3', 11, 'placed',    '2026-01-01 13:00:00');

CREATE VIEW clean_events AS
SELECT DISTINCT event_id, order_id, event_type, event_at
FROM raw_events;

SELECT
    order_id,
    MAX(CASE WHEN event_type = 'placed' THEN event_at END) AS placed_at,
    MAX(CASE WHEN event_type = 'delivered' THEN event_at END) AS delivered_at
FROM clean_events
GROUP BY order_id
ORDER BY order_id;
-- Result: order 10 has both times. Order 11 has no delivery time yet.
