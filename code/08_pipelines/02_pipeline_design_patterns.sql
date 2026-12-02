-- Pipeline Design Patterns

-- SQL: write, audit, publish
CREATE TABLE published_orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE staged_orders (id INTEGER, total REAL);
INSERT INTO staged_orders VALUES (1, 20), (2, 30);
SELECT COUNT(*) AS problems FROM (
    SELECT id FROM staged_orders GROUP BY id HAVING COUNT(*) > 1
    UNION ALL
    SELECT id FROM staged_orders WHERE total < 0
) AS x;
BEGIN;
DELETE FROM published_orders;
INSERT INTO published_orders SELECT * FROM staged_orders;
COMMIT;
SELECT COUNT(*), SUM(total) FROM published_orders;
-- Result: 0 problems, then 2 rows totaling 50
