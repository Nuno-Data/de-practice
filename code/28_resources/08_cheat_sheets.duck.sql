-- Cheat Sheets

-- SQL: rank functions on the same data
SELECT v, ROW_NUMBER() OVER (ORDER BY v DESC, name) AS rn, RANK() OVER (ORDER BY v DESC) AS rk, DENSE_RANK() OVER (ORDER BY v DESC) AS drk FROM (VALUES ('a', 300), ('b', 300), ('c', 100)) t(name, v) ORDER BY rn;
-- Result: (300, 1, 1, 1), (300, 2, 1, 1), (100, 3, 3, 2)
