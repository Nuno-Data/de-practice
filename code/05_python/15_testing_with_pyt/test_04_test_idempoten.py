# Testing with pytest: Test idempotency with a database

import sqlite3

def load(db, rows):
    db.executemany(
        "INSERT INTO orders VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET total = excluded.total",
        rows,
    )

def test_load_twice():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL)")
    load(db, [(1, 20)])
    load(db, [(1, 20)])
    assert db.execute("SELECT COUNT(*), SUM(total) FROM orders").fetchone() == (1, 20)
    db.close()

# Result: 1 passed
