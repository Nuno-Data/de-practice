-- NULL Handling

-- Find and replace nulls
CREATE TABLE customers (id INTEGER, city TEXT, discount REAL);
INSERT INTO customers VALUES (1, 'Porto', 10), (2, NULL, NULL), (3, 'Lisbon', 0);
SELECT id FROM customers WHERE city IS NULL;
SELECT id, COALESCE(city, 'Unknown') AS city FROM customers ORDER BY id;
-- Result: ID 2 is missing a city and displays Unknown.

-- See three-valued logic
SELECT COUNT(*) FROM customers WHERE city <> 'Porto';
SELECT COUNT(*) FROM customers WHERE city <> 'Porto' OR city IS NULL;
-- Result: 1, then 2

-- Avoid division by zero
CREATE TABLE campaigns (id INTEGER, clicks INTEGER, views INTEGER);
INSERT INTO campaigns VALUES (1, 5, 100), (2, 0, 0);
SELECT id, 1.0 * clicks / NULLIF(views, 0) AS rate FROM campaigns ORDER BY id;
-- Result: 0.05, then null

-- Understand averages
SELECT AVG(discount), AVG(COALESCE(discount, 0)) FROM customers;
-- Result: 5 and about 3.33. Choose based on what null means.

-- Detect changed values, including nulls
CREATE TABLE old_values (id INTEGER, value TEXT);
CREATE TABLE new_values (id INTEGER, value TEXT);
INSERT INTO old_values VALUES (1, NULL), (2, 'A'), (3, NULL);
INSERT INTO new_values VALUES (1, 'B'), (2, 'A'), (3, NULL);
SELECT o.id FROM old_values AS o JOIN new_values AS n ON n.id = o.id
WHERE o.value IS DISTINCT FROM n.value;
-- Result: 1

-- Normalize blank text
SELECT COALESCE(NULLIF(TRIM('   '), ''), 'Missing');
-- Result: Missing
