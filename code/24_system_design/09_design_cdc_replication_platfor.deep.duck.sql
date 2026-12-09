-- Design: CDC Replication Platform

-- Building SCD2 history from the change log
CREATE TABLE log AS SELECT * FROM (VALUES (7, 'Lisbon', TIMESTAMP '2026-01-10 09:00'), (7, 'Porto', TIMESTAMP '2026-06-01 12:00'), (7, 'Braga', TIMESTAMP '2026-11-20 08:30')) AS t(customer_id, city, committed_at);
SELECT city, committed_at AS valid_from, LEAD(committed_at) OVER (PARTITION BY customer_id ORDER BY committed_at) AS valid_to FROM log ORDER BY valid_from;
-- Result: Lisbon until June, Porto until November, Braga with no end (current). The change log gives exact history for free.
