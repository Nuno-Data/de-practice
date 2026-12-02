-- Zones and Medallion Architecture

-- SQL: reconcile movement
CREATE TABLE layer_counts AS SELECT * FROM (VALUES ('bronze', 3), ('silver', 1), ('quarantine', 1), ('duplicate', 1)) AS t(layer, row_count);
SELECT (SELECT row_count FROM layer_counts WHERE layer = 'bronze')
    = (SELECT SUM(row_count) FROM layer_counts WHERE layer <> 'bronze') AS balanced;
-- Result: true
