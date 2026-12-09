-- CTEs and Recursive CTEs

-- Bill of materials
CREATE TABLE parts AS SELECT * FROM (VALUES ('bike', 'wheel', 2), ('wheel', 'spoke', 32), ('wheel', 'rim', 1), ('spoke', 'screw', 1)) AS t(parent, child, quantity);

WITH RECURSIVE needed AS (
    SELECT child, quantity FROM parts WHERE parent = 'bike'
    UNION ALL
    SELECT p.child, n.quantity * p.quantity FROM needed AS n JOIN parts AS p ON p.parent = n.child
)
SELECT child, SUM(quantity) AS total FROM needed GROUP BY child ORDER BY child;
-- Result: rim 2, screw 64, spoke 64, wheel 2
