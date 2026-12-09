-- Types of Data Tests

-- Write, audit, publish
CREATE TABLE prod AS SELECT * FROM (VALUES (1, 10.0), (2, 20.0)) AS t(id, amount);
CREATE TABLE staging AS SELECT * FROM (VALUES (1, 10.0), (2, 20.0), (3, -4.0)) AS t(id, amount);
CREATE TABLE audit AS SELECT COUNT(*) AS failures FROM staging WHERE amount < 0;
INSERT INTO prod SELECT * FROM staging WHERE (SELECT failures FROM audit) = 0 AND id NOT IN (SELECT id FROM prod);
SELECT (SELECT failures FROM audit) AS failures, COUNT(*) AS prod_rows FROM prod;
-- Result: 1 failure, production still has 2 rows. The bad batch was not published.
