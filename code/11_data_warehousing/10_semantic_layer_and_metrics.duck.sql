-- Semantic Layer and Metrics

-- SQL: define net revenue once
CREATE TABLE orders AS SELECT * FROM (VALUES
    (1, 'paid', 100, 10), (2, 'cancelled', 50, 0), (3, 'paid', 40, 5)
) AS t(id, status, gross, refund);
CREATE VIEW metric_orders AS
SELECT *, CASE WHEN status = 'paid' THEN gross - refund ELSE 0 END AS net_revenue FROM orders;
SELECT SUM(net_revenue) FROM metric_orders;
-- Result: 125

-- SQL: calculate a ratio correctly
CREATE TABLE traffic AS SELECT * FROM (VALUES ('A', 1, 10), ('B', 90, 100)) AS t(channel, orders, visits);
SELECT AVG(orders / visits) AS average_rate, SUM(orders) / SUM(visits) AS total_rate FROM traffic;
-- Result: the simple average is 0.5, while the total rate is about 0.827.

-- SQL: avoid double counting across grains
CREATE TABLE lines AS SELECT * FROM (VALUES (1, 1, 60), (1, 2, 40)) AS t(order_id, line_id, amount);
CREATE TABLE fees AS SELECT * FROM (VALUES (1, 5)) AS t(order_id, fee);
SELECT SUM(amount) AS sales, (SELECT SUM(fee) FROM fees) AS fees FROM lines;
-- Result: 100 sales and 5 fees. Joining fees to lines first would repeat the fee.
