-- Normalization: 1NF to BCNF

-- Detect a dependency that does not hold
CREATE TABLE flat AS SELECT * FROM (VALUES (1, 'A', 'Porto'), (2, 'A', 'Porto'), (3, 'A', 'Lisbon'), (4, 'B', 'Faro')) AS t(order_id, customer, city);

SELECT customer, COUNT(DISTINCT city) AS cities FROM flat GROUP BY customer HAVING COUNT(DISTINCT city) > 1;
-- Result: customer A has 2 cities. Either the data is inconsistent, or the city belongs to the order and not to the customer. Only the business can say which.
