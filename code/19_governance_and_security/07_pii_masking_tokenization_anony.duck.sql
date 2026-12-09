-- PII: Masking, Tokenization, Anonymization

-- k-anonymity check
CREATE TABLE people AS SELECT * FROM (VALUES ('20-29', '40', 'flu'), ('20-29', '40', 'cold'), ('30-39', '41', 'flu'), ('30-39', '41', 'asthma'), ('60-69', '45', 'diabetes')) AS t(age_band, area, diagnosis);
SELECT age_band, area, COUNT(*) AS k FROM people GROUP BY age_band, area HAVING COUNT(*) < 2;
-- Result: 60-69 in area 45 with k = 1. That person is identifiable, so generalize more or suppress.
