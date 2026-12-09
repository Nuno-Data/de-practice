-- Full vs Incremental Loads

-- The change on the other side of a join
CREATE TABLE facts AS SELECT * FROM (VALUES (1, 7, 1), (2, 7, 5)) AS t(order_id, customer_id, updated_at);
CREATE TABLE customers AS SELECT * FROM (VALUES (7, 'Lisbon', 9)) AS t(customer_id, city, updated_at);

SELECT COUNT(*) AS found_by_fact_only FROM facts WHERE updated_at > 8;

SELECT COUNT(*) AS found_by_both FROM facts AS f JOIN customers AS c USING (customer_id) WHERE f.updated_at > 8 OR c.updated_at > 8;
-- Result: 0, then 2. The customer moved, so both old orders need an update.
