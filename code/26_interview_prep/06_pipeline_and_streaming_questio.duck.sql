-- Pipeline and Streaming Questions

-- Strong answer: A rerun must not create duplicates or partial results. Options: overwrite a whole partition (delete-insert or insert overwrite for the run's date), MERGE on a business key, write to a staging table and swap atomically, and use deterministic inputs (the run's logical date, not now()).
CREATE TABLE target (id INTEGER PRIMARY KEY, amount DOUBLE);
INSERT INTO target VALUES (1, 10.0), (2, 20.0);
INSERT OR REPLACE INTO target VALUES (2, 25.0), (3, 30.0);
INSERT OR REPLACE INTO target VALUES (2, 25.0), (3, 30.0);
SELECT count(*), sum(amount) FROM target;
-- Result: (3, 65.0). Running the same upsert twice leaves the same result: idempotent.
