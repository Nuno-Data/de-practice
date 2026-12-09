-- Docker Images and Layers

-- SQL: biggest layers in an image
CREATE TABLE layers AS SELECT * FROM (VALUES (1, 'base os', 75), (2, 'apt packages', 210), (3, 'pip install', 380), (4, 'source code', 2)) AS t(pos, step, mb);
SELECT step, mb, round(mb * 100.0 / SUM(mb) OVER (), 1) AS pct FROM layers ORDER BY mb DESC LIMIT 2;
-- Result: pip install 380 (57.0 percent) and apt packages 210 (31.5 percent): the places to slim down.
