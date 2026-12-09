-- Data Observability

-- SQL: schema change detection
CREATE TABLE snap_yesterday AS SELECT * FROM (VALUES ('orders', 'id', 'INTEGER'), ('orders', 'amount', 'DECIMAL'), ('orders', 'note', 'VARCHAR')) AS t(tbl, col, typ);
CREATE TABLE snap_today AS SELECT * FROM (VALUES ('orders', 'id', 'INTEGER'), ('orders', 'amount', 'VARCHAR'), ('orders', 'channel', 'VARCHAR')) AS t(tbl, col, typ);
SELECT COALESCE(y.col, t.col) AS col, y.typ AS was, t.typ AS now FROM snap_yesterday y FULL JOIN snap_today t USING (tbl, col) WHERE y.typ IS DISTINCT FROM t.typ ORDER BY col;
-- Result: amount DECIMAL to VARCHAR, channel added, note removed
