-- File and Object Storage Ingestion

-- Replace a corrected file
CREATE TABLE rows_by_file (file_name VARCHAR, version INTEGER, id INTEGER, total INTEGER);
INSERT INTO rows_by_file VALUES ('jan.csv', 1, 1, 50), ('jan.csv', 1, 2, 99), ('feb.csv', 1, 3, 10);
BEGIN;
DELETE FROM rows_by_file WHERE file_name = 'jan.csv' AND version < 2;
INSERT INTO rows_by_file VALUES ('jan.csv', 2, 1, 50), ('jan.csv', 2, 2, 20);
COMMIT;
SELECT COUNT(*) AS row_count, SUM(total) AS total FROM rows_by_file;
-- Result: 3 rows and 80. January was replaced as a unit and February was untouched.
