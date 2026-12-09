-- Unity Catalog

-- A row filter for each user
CREATE OR REPLACE TABLE sales AS SELECT * FROM (VALUES ('PT', 10), ('ES', 20), ('PT', 5)) AS t(country, amount);
CREATE OR REPLACE TABLE access AS SELECT * FROM (VALUES ('ana', 'PT'), ('boss', 'PT'), ('boss', 'ES')) AS t(username, country);
SELECT a.username, SUM(s.amount) AS visible FROM access AS a JOIN sales AS s USING (country) GROUP BY a.username ORDER BY a.username;
-- Result: ana sees 15 and boss sees 35.
