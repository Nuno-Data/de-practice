-- CI-CD for Data Pipelines and Schema Changes

-- SQL: expand and contract a column rename
CREATE TABLE customers (id INTEGER, mail VARCHAR);
INSERT INTO customers VALUES (1, 'ana@example.com');
ALTER TABLE customers ADD COLUMN email VARCHAR;
UPDATE customers SET email = mail;
SELECT id, mail, email FROM customers;
-- Result: both columns present. Readers move to email, then mail is dropped in a later release.

-- SQL: data diff before merging
CREATE TABLE prod_sales AS SELECT * FROM (VALUES ('PT', 100), ('ES', 80)) AS t(country, revenue);
CREATE TABLE ci_sales AS SELECT * FROM (VALUES ('PT', 100), ('ES', 95), ('FR', 10)) AS t(country, revenue);
SELECT COALESCE(p.country, c.country) AS country, p.revenue AS prod, c.revenue AS ci FROM prod_sales p FULL JOIN ci_sales c USING (country) WHERE p.revenue IS DISTINCT FROM c.revenue ORDER BY country;
-- Result: ES 80 to 95 and FR new. The reviewer checks that these changes are intended.
