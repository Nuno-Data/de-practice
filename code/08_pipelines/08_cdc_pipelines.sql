-- CDC Pipelines

-- SQL: compact changes before applying
CREATE TABLE changes (position INTEGER, id INTEGER, op TEXT, city TEXT);
INSERT INTO changes VALUES (1, 1, 'I', 'Porto'), (2, 1, 'U', 'Lisbon'), (3, 2, 'I', 'Faro'), (4, 2, 'D', NULL);
SELECT id, op, city FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY position DESC) AS rn FROM changes
) AS x WHERE rn = 1 ORDER BY id;
-- Result: 1 U Lisbon, 2 D null

-- SQL: reconcile source and target
CREATE TABLE source_customers (id INTEGER, city TEXT);
CREATE TABLE target_customers (id INTEGER, city TEXT);
INSERT INTO source_customers VALUES (1, 'Lisbon'), (2, 'Faro');
INSERT INTO target_customers VALUES (1, 'Lisbon'), (2, 'Braga');
SELECT * FROM source_customers EXCEPT SELECT * FROM target_customers;
-- Result: (2, Faro)
