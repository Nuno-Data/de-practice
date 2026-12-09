-- What a Data Warehouse Is

-- Two clocks, two answers
CREATE OR REPLACE TABLE price_bt AS SELECT * FROM (VALUES
    (10, DATE '2026-01-01', DATE '2026-01-01'),
    (12, DATE '2026-03-01', DATE '2026-03-05')
) AS t(price, valid_from, known_from);
SELECT
    (SELECT ARG_MAX(price, valid_from) FROM price_bt WHERE valid_from <= DATE '2026-03-02') AS true_price,
    (SELECT ARG_MAX(price, valid_from) FROM price_bt
     WHERE valid_from <= DATE '2026-03-02' AND known_from <= DATE '2026-03-02') AS price_we_reported;
-- Result: 12 and 10
