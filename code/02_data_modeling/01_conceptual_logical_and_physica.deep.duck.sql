-- Conceptual, Logical and Physical Models

-- Enforce a logical rule physically
CREATE TABLE copies (barcode VARCHAR PRIMARY KEY, isbn VARCHAR NOT NULL);
CREATE TABLE loans (loan_id INTEGER PRIMARY KEY, barcode VARCHAR, member_id INTEGER, returned BOOLEAN);
INSERT INTO copies VALUES ('c1', 'isbn1'), ('c2', 'isbn1');
INSERT INTO loans VALUES (1, 'c1', 7, false), (2, 'c2', 8, false), (3, 'c1', 9, false);

SELECT barcode, COUNT(*) AS open_loans FROM loans WHERE NOT returned GROUP BY barcode HAVING COUNT(*) > 1;
-- Result: c1 has 2 open loans, which breaks the rule. Two members may share a title, but not a copy.
