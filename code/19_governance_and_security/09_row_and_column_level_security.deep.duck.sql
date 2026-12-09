-- Row and Column-Level Security

-- Policies on the table apply to every query
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 10), (2, 'Lisboa', 20), (3, 'Porto', 30)) AS t(id, store, amount);
CREATE TABLE access_map AS SELECT * FROM (VALUES ('ana', 'Porto')) AS t(usr, store);
CREATE MACRO orders_for(u) AS TABLE SELECT o.* FROM orders o WHERE o.store IN (SELECT store FROM access_map WHERE usr = u);
SELECT COUNT(*), SUM(amount) FROM orders_for('ana');
-- Result: 2 orders, 40. A table macro imitates a policy here, while real engines attach it to the table itself.

-- A related table leaks hidden rows
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 10), (2, 20), (3, 30)) AS t(order_id, paid);
SELECT COUNT(*) AS visible_orders, (SELECT COUNT(*) FROM payments) AS visible_payments FROM orders_for('ana');
-- Result: 2 orders but 3 payments. The payments table needs the same policy.
