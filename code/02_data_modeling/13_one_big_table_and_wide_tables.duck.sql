-- One Big Table and Wide Tables

-- Point-in-time features
CREATE TABLE orders AS SELECT * FROM (VALUES (1, DATE '2026-01-10', 50), (1, DATE '2026-03-05', 70), (2, DATE '2026-02-01', 20)) AS t(customer_id, day, total);
CREATE TABLE labels AS SELECT * FROM (VALUES (1, DATE '2026-03-01'), (2, DATE '2026-03-01')) AS t(customer_id, as_of);

SELECT l.customer_id, SUM(o.total) AS leaking, COALESCE(SUM(o.total) FILTER (WHERE o.day < l.as_of), 0) AS correct
FROM labels AS l LEFT JOIN orders AS o USING (customer_id) GROUP BY l.customer_id ORDER BY l.customer_id;
-- Result: customer 1 has 120 with leakage and 50 correctly. The March 5 order was not known on March 1.
