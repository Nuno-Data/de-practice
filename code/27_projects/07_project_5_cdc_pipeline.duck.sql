-- Project 5: CDC Pipeline

-- SQL: apply the batch with MERGE, including deletes
CREATE TABLE customers (id INTEGER PRIMARY KEY, plan VARCHAR, updated_ms BIGINT);
INSERT INTO customers VALUES (3, 'basic', 500);
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'c', 1000, 'basic'), (2, 'c', 1100, 'pro'), (1, 'u', 1200, 'pro'), (2, 'd', 1300, 'pro'), (3, 'u', 1250, 'pro')) AS t(id, op, ts_ms, plan);
MERGE INTO customers t USING (SELECT * FROM changes QUALIFY row_number() OVER (PARTITION BY id ORDER BY ts_ms DESC) = 1) s ON t.id = s.id WHEN MATCHED AND s.op = 'd' THEN DELETE WHEN MATCHED AND s.ts_ms > t.updated_ms THEN UPDATE SET plan = s.plan, updated_ms = s.ts_ms WHEN NOT MATCHED AND s.op <> 'd' THEN INSERT VALUES (s.id, s.plan, s.ts_ms);
SELECT * FROM customers ORDER BY id;
-- Result: (1, pro, 1200), (3, pro, 1250). Customer 1 was created and upgraded in the same batch, so only the latest event is applied; customer 2 was created and deleted in the same batch, so it never appears; customer 3 is updated. Replaying the batch gives the same table.

-- SQL: point-in-time question from the history table
SELECT id, plan FROM changes WHERE ts_ms <= 1150 QUALIFY row_number() OVER (PARTITION BY id ORDER BY ts_ms DESC) = 1 ORDER BY id;
-- Result: (1, basic), (2, pro). At time 1150 customer 1 was still on basic and customer 2 still existed.
