-- Tools: Great Expectations, Soda, dbt Tests

-- A singular test as SQL
CREATE TABLE fct_orders AS SELECT * FROM (VALUES (1, 3, 10.0, 30.0), (2, 2, 5.0, 12.0)) AS t(id, qty, price, total);
SELECT id, qty * price AS expected, total FROM fct_orders WHERE ABS(qty * price - total) > 0.01;
-- Result: order 2, expected 10.0, total 12.0. In dbt this query in tests/ fails the build.
