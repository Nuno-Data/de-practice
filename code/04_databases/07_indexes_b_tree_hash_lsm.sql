-- Indexes: B-Tree, Hash, LSM

-- Composite index and leading column (SQLite)
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT, total REAL);
CREATE INDEX ix_customer_status ON orders (customer_id, status);
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE customer_id = 7 AND status = 'paid';
EXPLAIN QUERY PLAN SELECT total FROM orders WHERE status = 'paid';
-- Result: the first query searches the index, while the second scans the table.

-- Partial index
CREATE INDEX ix_open_orders ON orders (customer_id) WHERE status = 'open';
EXPLAIN QUERY PLAN SELECT id FROM orders WHERE customer_id = 7 AND status = 'open';
-- Result: SQLite can choose an index. The partial index contains only open orders, although the optimizer may prefer another one.

-- Unique index
CREATE TABLE users (id INTEGER, email TEXT);
CREATE UNIQUE INDEX ux_users_email ON users (email);
INSERT INTO users VALUES (1, 'ana@example.com');
INSERT INTO users VALUES (2, 'ana@example.com') ON CONFLICT DO NOTHING;
SELECT COUNT(*) FROM users;
-- Result: 1
