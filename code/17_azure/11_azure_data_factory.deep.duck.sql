-- Azure Data Factory

-- Safe watermark update
CREATE TABLE control (name VARCHAR, watermark INTEGER);
INSERT INTO control VALUES ('orders', 100);
UPDATE control SET watermark = 150 WHERE name = 'orders' AND watermark = 100;
UPDATE control SET watermark = 130 WHERE name = 'orders' AND watermark = 100;
SELECT watermark FROM control;
-- Result: 150. The second run started with an old value and changes nothing.
