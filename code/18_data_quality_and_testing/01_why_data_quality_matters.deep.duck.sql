-- Why Data Quality Matters

-- A partial load that looks fine
CREATE TABLE loaded AS SELECT * FROM (VALUES ('PT', 4000), ('ES', 3900)) AS t(country, orders);
CREATE TABLE expected AS SELECT * FROM (VALUES ('PT'), ('ES'), ('FR')) AS t(country);
SELECT e.country FROM expected e LEFT JOIN loaded l USING (country) WHERE l.country IS NULL;
-- Result: FR. The job succeeded, but one country's file never arrived.
