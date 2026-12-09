-- Text Processing: grep, sed, awk

-- The same file read correctly
COPY (SELECT * FROM (VALUES (1, 'Silva, Ana', 10), (2, 'Rui', 20)) t(id, name, amount)) TO 'people.csv' (HEADER, DELIMITER ',');
SELECT SUM(amount) FROM read_csv('people.csv');
-- Result: 30. A real CSV parser handles the quoted comma.
