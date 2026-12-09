-- Dimension Tables

-- Build an inferred member
CREATE TABLE dim (customer_key INTEGER, customer_id VARCHAR, name VARCHAR, inferred BOOLEAN);
CREATE TABLE stg AS SELECT * FROM (VALUES (10, 'C1', 20), (11, 'C9', 30)) AS t(order_id, customer_id, amount);
INSERT INTO dim VALUES (1, 'C1', 'Ana', false);
INSERT INTO dim SELECT 2, customer_id, 'Unknown', true FROM stg WHERE customer_id NOT IN (SELECT customer_id FROM dim);

SELECT SUM(s.amount) AS total, COUNT(*) FILTER (WHERE d.inferred) AS inferred_rows
FROM stg AS s JOIN dim AS d USING (customer_id);

UPDATE dim SET name = 'Rui', inferred = false WHERE customer_id = 'C9';
SELECT name FROM dim ORDER BY customer_key;
-- Result: total 50 with 1 inferred row, so nothing was lost. Later Rui's details arrive and no fact needs to change.
