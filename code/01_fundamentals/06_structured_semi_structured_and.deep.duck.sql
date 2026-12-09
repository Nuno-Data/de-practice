-- Structured, Semi-Structured and Unstructured Data

-- The multiplication trap
CREATE TABLE o AS SELECT 1 AS id, [10, 20, 30] AS items, ['card', 'voucher'] AS payments;
SELECT COUNT(*) AS bad_rows, SUM(item) AS bad_total
FROM (SELECT id, unnest(items) AS item, payments FROM o) CROSS JOIN unnest(payments) AS p(pay);
-- Result: 6 rows and a total of 120. The true total is 60.
