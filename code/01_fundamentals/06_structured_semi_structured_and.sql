-- Structured, Semi-Structured and Unstructured Data

-- SQL: query JSON (SQLite syntax)
CREATE TABLE raw_json (body TEXT);
INSERT INTO raw_json VALUES
    ('{"order_id":1042,"items":[{"sku":"A1","qty":2},{"sku":"B2","qty":1}]}');

SELECT
    json_extract(r.body, '$.order_id') AS order_id,
    json_extract(i.value, '$.sku') AS sku,
    json_extract(i.value, '$.qty') AS qty
FROM raw_json AS r, json_each(r.body, '$.items') AS i
ORDER BY sku;
-- Result: one row for A1 and one for B2. JSON functions differ between databases.
