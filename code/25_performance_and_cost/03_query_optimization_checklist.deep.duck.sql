-- Query Optimization Checklist

-- Window function instead of a self-join
CREATE TABLE sales AS SELECT i AS id, i % 100 AS store, (i * 7) % 1000 AS amount FROM range(100000) t(i);
SELECT count(*) FROM (SELECT id, amount, max(amount) OVER (PARTITION BY store) AS best FROM sales) WHERE amount = best;
-- Result: 10000. One pass finds every sale equal to its store's maximum; a self-join against a grouped subquery would read the table twice.

-- Semi-join instead of JOIN plus DISTINCT
CREATE TABLE clicks AS SELECT i % 100 AS store FROM range(50000) t(i);
SELECT count(*) FROM (SELECT DISTINCT s.store FROM sales s JOIN clicks c ON s.store = c.store);
SELECT count(DISTINCT store) FROM sales s WHERE EXISTS (SELECT 1 FROM clicks c WHERE c.store = s.store);
-- Result: 100 both times. The JOIN version first builds 50 million row pairs and then removes duplicates; the EXISTS version stops at the first match.
