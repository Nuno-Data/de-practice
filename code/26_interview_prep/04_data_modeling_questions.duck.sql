-- Data Modeling Questions

-- Strong answer: Every column must be true at that grain. Mixing grains (order lines and order totals in one table) leads to double counting when people sum.
CREATE TABLE mixed AS SELECT * FROM (VALUES (1, 'pen', 2.0, 10.0), (1, 'ink', 8.0, 10.0), (2, 'pad', 5.0, 5.0)) AS t(order_id, product, line_amount, order_shipping);
SELECT sum(line_amount) AS revenue, sum(order_shipping) AS wrong_shipping, (SELECT sum(s) FROM (SELECT DISTINCT order_id, order_shipping AS s FROM mixed)) AS right_shipping FROM mixed;
-- Result: (15.0, 25.0, 15.0). Order-level shipping repeated on each line is summed twice for order 1.

-- Strong answer: When a tracked attribute changes, close the current row (valid_to = change time, is_current = false) and insert a new row with a new surrogate key. Facts store the surrogate key that was current at the event time, found by a range join on the natural key and valid_from to valid_to.
CREATE TABLE dim_customer AS SELECT * FROM (VALUES (101, 7, 'Basic', TIMESTAMP '2026-01-01', TIMESTAMP '2026-06-01'), (102, 7, 'Gold', TIMESTAMP '2026-06-01', TIMESTAMP '9999-12-31')) AS t(customer_key, customer_id, tier, valid_from, valid_to);
CREATE TABLE raw_orders AS SELECT * FROM (VALUES (1, 7, TIMESTAMP '2026-03-10', 50.0), (2, 7, TIMESTAMP '2026-07-02', 80.0)) AS t(order_id, customer_id, ordered_at, amount);
SELECT o.order_id, d.customer_key, d.tier FROM raw_orders o JOIN dim_customer d ON o.customer_id = d.customer_id AND o.ordered_at >= d.valid_from AND o.ordered_at < d.valid_to ORDER BY o.order_id;
-- Result: (1, 101, Basic), (2, 102, Gold). Revenue by tier stays historically correct: the March order counts as Basic even after the upgrade.
