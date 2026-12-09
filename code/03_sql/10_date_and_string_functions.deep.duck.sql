-- Date and String Functions

-- Month arithmetic is not reversible
SELECT DATE '2026-01-31' + INTERVAL 1 MONTH AS plus_one,
       DATE '2026-01-31' + INTERVAL 1 MONTH - INTERVAL 1 MONTH AS back_again;

SELECT date_diff('year', DATE '2025-12-31', DATE '2026-01-01') AS boundaries_crossed;
-- Result: February 28, then January 28 rather than 31. The year difference is 1 although only one day passed.
