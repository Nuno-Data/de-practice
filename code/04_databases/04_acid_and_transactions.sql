-- ACID and Transactions

-- Use a savepoint
CREATE TABLE items (id INTEGER);
BEGIN;
INSERT INTO items VALUES (1);
SAVEPOINT before_second;
INSERT INTO items VALUES (2);
ROLLBACK TO before_second;
INSERT INTO items VALUES (3);
COMMIT;
SELECT id FROM items ORDER BY id;
-- Result: 1, 3

-- Transactional outbox
CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE outbox (event_id TEXT PRIMARY KEY, body TEXT, published INTEGER DEFAULT 0);
BEGIN;
INSERT INTO orders VALUES (10, 50);
INSERT INTO outbox (event_id, body) VALUES ('e1', '{"order_id":10}');
COMMIT;
SELECT event_id, body FROM outbox WHERE published = 0;
-- Result: e1 is ready to publish. Consumers still need to handle duplicate delivery.
