-- Event Time, Processing Time and Watermarks

-- SQL: find late arrivals
CREATE TABLE events (id INTEGER, event_time TEXT, received_time TEXT);
INSERT INTO events VALUES (1, '2026-01-01 10:00:00', '2026-01-01 10:01:00'), (2, '2026-01-01 10:00:00', '2026-01-01 10:20:00');
SELECT id FROM events WHERE JULIANDAY(received_time) - JULIANDAY(event_time) > 10.0 / 1440;
-- Result: 2
