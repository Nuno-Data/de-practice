-- Security and Cost Management

-- Concentration of cost
CREATE OR REPLACE TABLE cost AS SELECT * FROM (VALUES ('etl_main', 500), ('idle_wh', 300), ('ml', 90), ('a', 40), ('b', 30), ('c', 25), ('d', 15)) AS t(item, eur);
SELECT item, eur, ROUND(100.0 * SUM(eur) OVER (ORDER BY eur DESC) / SUM(eur) OVER (), 1) AS running_pct FROM cost ORDER BY eur DESC LIMIT 3;
-- Result: etl_main reaches 50.0 percent, idle_wh 80.0 and ml 89.0.
